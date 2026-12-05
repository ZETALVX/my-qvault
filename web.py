"""Authenticated HTTPS interface for the bundled MY-QVAULT CLI."""
import argparse
import getpass
import hashlib
import hmac
import json
import os
from pathlib import Path
import shutil
import ssl
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit, quote

BASE = Path(__file__).resolve().parent
ENGINE = BASE / ("my-qvault.exe" if os.name == "nt" else "my-qvault")
job = threading.Lock()
auth_lock = threading.Lock()
failures = {}

def local(name):
    if not isinstance(name,str) or Path(name).is_absolute() or '..' in Path(name).parts:
        raise ValueError("Unauthorized path")
    p = workspace / name
    if not p.resolve().is_relative_to(workspace) or any(x.is_symlink() for x in (p,*p.parents) if x.is_relative_to(workspace)):
        raise ValueError("Unauthorized path")
    return p

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def reply(self,status,data=b"",mime="application/json",headers=None):
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        for k,v in (headers or {}).items(): self.send_header(k,v)
        self.end_headers()
        if data: self.wfile.write(data)

    def authorized(self):
        ip=self.client_address[0]
        with auth_lock:
            count,start=failures.get(ip,(0,0))
            if time.monotonic()-start>60: count,start=0,time.monotonic()
            if count>=8:
                self.reply(429);return False
            token=self.headers.get("Authorization","").encode()
            if hmac.compare_digest(hashlib.sha256(token).digest(), login):return True
            if token: failures[ip]=(count+1,start)
        self.reply(401,headers={"WWW-Authenticate":'Basic realm="MY-QVAULT", charset="UTF-8"'})
        return False

    def do_GET(self):
        if not self.authorized():return
        url=urlsplit(self.path)
        try:
            if url.path=="/":self.reply(200,(BASE/"web.html").read_bytes(),"text/html; charset=utf-8");return
            if url.path=="/languages.json":self.reply(200,(BASE/"assets"/"languages.json").read_bytes(),"application/json; charset=utf-8");return
            if url.path=="/wordmark.png":self.reply(200,(BASE/"assets"/"wordmark.png").read_bytes(),"image/png");return
            if url.path=="/brand.png":self.reply(200,(BASE/"assets"/"header.png").read_bytes(),"image/png");return
            p=local(parse_qs(url.query).get("path",[""])[0])
            if url.path=="/list":
                rows=[(x.name,x.is_dir()) for x in p.iterdir() if not x.is_symlink() and not x.name.startswith(".") and (x.is_file() or x.is_dir())]
                self.reply(200,json.dumps(sorted(rows,key=lambda x:(not x[1],x[0].casefold()))).encode());return
            if url.path=="/download" and p.is_file():
                with p.open("rb") as f:
                    self.send_response(200);self.send_header("Content-Type","application/octet-stream");self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(os.fstat(f.fileno()).st_size));self.send_header("Content-Disposition","attachment; filename*=UTF-8''"+quote(p.name));self.end_headers();shutil.copyfileobj(f,self.wfile)
                return
            self.reply(404)
        except (ValueError,OSError) as exc:self.reply(400,str(exc).encode(),"text/plain")

    def do_POST(self):
        if not self.authorized():return
        if self.headers.get("X-QVault")!="1" or self.headers.get("Sec-Fetch-Site")=="cross-site":
            self.reply(403);return
        if not job.acquire(False): self.reply(409,b"Operation in progress");return
        try:
            size=int(self.headers.get("Content-Length","-1"))
            url=urlsplit(self.path)
            if url.path=="/upload":
                if not 0<=size<=4*1024**3:raise ValueError("Upload limit: 4 GiB")
                dst=local(parse_qs(url.query)["path"][0])
                import tempfile
                with tempfile.NamedTemporaryFile(dir=dst.parent,prefix=".upload-",delete=False) as f:
                    temp=Path(f.name)
                    try:
                        while size:
                            block=self.rfile.read(min(size,1024**2))
                            if not block:raise ValueError("Incomplete upload")
                            f.write(block);size-=len(block)
                        f.close();os.link(temp,dst)
                    finally:temp.unlink(missing_ok=True)
            elif url.path=="/run":
                if not 0<size<=32768:raise ValueError("Invalid request")
                d=json.loads(self.rfile.read(size));cmd=d["cmd"]
                if cmd not in ("encrypt","decrypt","identity","public"):raise ValueError("Unknown operation")
                args=[str(ENGINE),cmd,"-pass-stdin","-out",str(local(d["out"]))]
                if cmd in ("encrypt","decrypt"):args+=["-in",str(local(d["src"]))]
                if d.get("key"):args+=["-recipient" if cmd=="encrypt" else "-identity",str(local(d["key"]))]
                if d.get("gzip") and cmd=="encrypt":args+=["-gzip"]
                p=d.get("password","");q=d.get("confirm","")
                if any(c in p+q for c in "\r\n"):raise ValueError("Invalid passphrase")
                r=subprocess.run(args,input=(p+"\n"+q+"\n").encode(),capture_output=True)
                if r.returncode:raise ValueError(r.stderr.decode(errors="replace").strip())
            else:self.reply(404);return
            self.reply(200,b'{}')
        except (KeyError,ValueError,OSError,TypeError) as exc:self.reply(400,str(exc).encode(),"text/plain; charset=utf-8")
        finally:job.release()

if __name__=="__main__":
    import base64
    parser=argparse.ArgumentParser()
    parser.add_argument("--listen",default="127.0.0.1");parser.add_argument("--port",default=8443,type=int)
    for opt in ("workspace","cert","key"):parser.add_argument("--"+opt,required=True,type=Path)
    opt=parser.parse_args();workspace=opt.workspace.resolve()
    if any(p.resolve().is_relative_to(workspace) for p in (opt.key,BASE)):parser.error("Choose a data folder separate from the application and TLS key")
    workspace.mkdir(mode=0o700,parents=True,exist_ok=True)
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.minimum_version=ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(opt.cert,opt.key)
    password=getpass.getpass("Set the web password for admin (at least 12 characters): ")
    if len(password)<12 or password!=getpass.getpass("Confirm web password: "):parser.error("Invalid password")
    login=hashlib.sha256(b"Basic "+base64.b64encode(("admin:"+password).encode())).digest()
    del password
    server=ThreadingHTTPServer((opt.listen,opt.port),Handler);server.socket=ctx.wrap_socket(server.socket,server_side=True)
    print(f"MY-QVAULT HTTPS on {opt.listen}:{opt.port} | Data: {workspace}",flush=True)
    server.serve_forever()
