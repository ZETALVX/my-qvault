"""Integration test using temporary files and a disposable random passphrase."""
import hashlib
import os
from pathlib import Path
import secrets
import subprocess
import tempfile

exe = Path(__file__).with_name("my-qvault.exe" if os.name == "nt" else "my-qvault").resolve()
pw = secrets.token_urlsafe(24)
def run(*args, password=pw, success=True):
    result = subprocess.run([exe, *args, "-pass-stdin"], input=((password+"\n")*2).encode(),capture_output=True)
    assert (result.returncode == 0) == success, (args,result.stderr)

with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    src=t/"source"
    src.mkdir()
    (src/"empty").mkdir()
    (src/"zero").touch()
    (src/"unicode-\u00e9.bin").write_bytes(os.urandom(180000))
    secret=t/"identity.age"
    pub=t/"public.txt"
    run("identity","-out",secret)
    run("public","-identity",secret,"-out",pub)
    assert pub.read_text().startswith("age1pq1")
    for mode in ("password","pq"):
        encrypted=t/(mode+".zqvault")
        enc_opts=["-recipient",pub] if mode=="pq" else ["-gzip"]
        dec_opts=["-identity",secret] if mode=="pq" else []
        run("encrypt","-in",src,"-out",encrypted,*enc_opts)
        restored=t/mode
        run("decrypt","-in",encrypted,"-out",restored,*dec_opts)
        for f in src.rglob("*"):
            output=restored/src.name/f.relative_to(src)
            assert output.is_dir() if f.is_dir() else output.read_bytes()==f.read_bytes()
        run("decrypt","-in",encrypted,"-out",restored,*dec_opts,success=False)
        broken=t/"broken"
        for data in [encrypted.read_bytes()[:-1],encrypted.read_bytes()[:-1]+bytes([encrypted.read_bytes()[-1]^127])]:
            broken.write_bytes(data)
            run("decrypt","-in",broken,"-out",t/"invalid",*dec_opts,success=False)
            assert not (t/"invalid").exists()
        run("decrypt","-in",encrypted,"-out",t/"wrong",*dec_opts,password="wrong credential",success=False)
        assert not (t/"wrong").exists()
    run("encrypt","-in",src,"-out",src/"recursive",success=False)
print("OK: password, PQ, recovery, Unicode, empty files, corruption, truncation, wrong credentials and destination checks")
