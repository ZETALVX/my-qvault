"""MY-QVAULT desktop. Python 3 + Tk; the bundled CLI performs all cryptography."""
import os
import webbrowser
from source_picker import pick_path
from pathlib import Path
import queue
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

BASE = Path(__file__).resolve().parent
ENGINE = BASE / ("my-qvault.exe" if os.name == "nt" else "my-qvault")
import json
import locale
import tempfile

catalog = json.loads((BASE / "assets/languages.json").read_text(encoding="utf-8"))
names = {row["name"]: code for code, row in catalog.items()}
config = Path(os.environ.get("APPDATA") or os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "My-Qvaul" / "language.txt"
try:
    language = config.read_text(encoding="utf-8").strip()
except OSError:
    if os.name == "nt":
        import ctypes
        language = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "en").split("_")[0]
    else:
        language = (locale.getlocale()[0] or "en").lower().split("_")[0]
if language not in catalog:
    language = "en"

def t(key):
    return catalog[language][key]

def switch_language(event):
    global language
    language = names[selector.get()]
    try:
        config.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=config.parent, delete=False) as f:
            f.write(language.encode())
        os.replace(f.name, config)
    except OSError:
        pass
    render()

root = tk.Tk()
root.title("MY-QVAULT - ZETALVX")
root.geometry("890x575")
root.minsize(760, 550)
root.configure(bg="#edeef1")
style = ttk.Style(root)
style.theme_use("clam")
style.configure(".", font=("Segoe UI", 10), background="#ffffff", foreground="#222936")
style.configure("TEntry", padding=8, fieldbackground="#f6f7fa")
style.configure("TButton", padding=(12, 8), background="#e5e8ec", borderwidth=0)
style.configure("Action.TButton", background="#78551f", foreground="white", padding=(22, 10))
style.map("Action.TButton", background=[("active", "#5f4318"), ("disabled", "#646a74")])
style.configure("TProgressbar", background="#af853d", troughcolor="#edeef1", thickness=4)
rail = tk.Frame(root, bg="#202631", width=226)
rail.pack(side="left", fill="y")
rail.pack_propagate(False)
logo = tk.PhotoImage(file=str(BASE / "assets" / "header.png"))
tk.Label(rail, image=logo, bg="#202631").pack(anchor="center", pady=(21, 5))
wordmark = tk.PhotoImage(file=str(BASE / "assets" / "wordmark.png"))
tk.Label(rail, image=wordmark, bg="#202631", borderwidth=0).pack(anchor="center", pady=(0, 12))
panel = ttk.Frame(root, padding=26)
panel.pack(expand=True, fill="both", padx=16, pady=16)
mode = tk.StringVar(value="Protect")
source = tk.StringVar()
destination = tk.StringVar()
credential = tk.StringVar()
advanced = tk.BooleanVar()
compression = tk.BooleanVar()
status = tk.StringVar()
busy = False
status_key = ""
events = queue.Queue()

def browse(kind, **options):
    try:
        return pick_path(root, kind, t, **options)
    except (OSError, ImportError) as exc:
        messagebox.showerror(t("failed"), str(exc), parent=root)
        return ""

def pick_source():
    encrypting = mode.get() == "Protect"
    name = browse("source" if encrypting else "file", current=source.get(),
                  title=t("source" if encrypting else "archive"), extension="" if encrypting else ".zqvault")
    if name:
        source.set(name)
        destination.set(name + (".zqvault" if encrypting else ".restored"))

def pick_dest():
    if mode.get() == "Open":
        parent = browse("folder", current=destination.get(), title=t("dest"))
        if parent:
            destination.set(str(Path(parent) / (Path(source.get()).stem + "-restored")))
    else:
        ext = {"Protect": ".zqvault", "Create identity": ".identity.age", "Export public key": ".pub"}[mode.get()]
        name = browse("save", current=destination.get(), title=t("save"), extension=ext)
        if name:
            destination.set(name)

def pick_key():
    public = mode.get() == "Protect"
    name = browse("file", current=credential.get(), title=t("public" if public else "private"),
                  extension=".pub" if public else ".identity.age")
    if name:
        credential.set(name)

def render(clear=False):
    global status_key
    if clear:
        status_key = ""
        for variable in (source, destination, credential, status):
            variable.set("")
        advanced.set(False)
        compression.set(False)
    for widget in body.winfo_children():
        widget.destroy()
    lang_label.configure(text=t("language"))
    author.configure(text=t("by") + " ZetaLvX")
    if status_key:
        status.set(t(status_key))
    m = mode.get()
    heading.configure(text=t(actions[m]))
    run_btn.configure(text=t(actions[m]))
    for name, btn in buttons.items():
        btn.configure(text=t(nav[name]),bg="#404857" if name==m else "#202631", fg="#f3d099" if name==m else "#ffffff")
    def field(title, variable, choose):
        ttk.Label(body, text=title).pack(anchor="w", pady=(5, 1))
        row = ttk.Frame(body)
        row.pack(fill="x")
        ttk.Entry(row, textvariable=variable).pack(side="left", expand=True, fill="x")
        ttk.Button(row, text=t("browse"), command=choose).pack(side="left")
        return row
    if m in ("Protect", "Open"):
        field(t("source") if m == "Protect" else t("archive"), source, pick_source)

    field(t("dest") if m == "Open" else t("save"), destination, pick_dest)
    if m in ("Open", "Protect"):
        ttk.Checkbutton(body, text=t("advanced"), variable=advanced, command=render).pack(anchor="w", pady=6)
        if advanced.get():
            field(t("public" if m == "Protect" else "private") + " (" + t("optional") + ")", credential, pick_key)
            if m == "Protect":
                ttk.Checkbutton(body, text=t("compress"), variable=compression).pack(anchor="w")
    elif m == "Export public key":
        field(t("private"), credential, pick_key)
    else:
        ttk.Label(body, text=t("backup"), wraplength=480).pack(anchor="w", pady=12)

class PassphraseDialog(simpledialog.Dialog):
    def __init__(self, prompt):
        self.prompt = prompt
        super().__init__(root, title="MY-QVAULT - ZETALVX")

    def body(self, frame):
        ttk.Label(frame, text=self.prompt, wraplength=420).pack(anchor="w", pady=6)
        self.entry = ttk.Entry(frame, show="•", width=34)
        self.entry.pack(fill="x")
        return self.entry

    def buttonbox(self):
        row = ttk.Frame(self, padding=8)
        row.pack(fill="x")
        ttk.Button(row, text=t("cancel"), command=self.cancel).pack(side="right")
        ttk.Button(row, text="OK", command=self.ok).pack(side="right", padx=6)
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)

    def apply(self):
        self.result = self.entry.get()

def execute():
    global busy, status_key
    if busy:
        return
    m = mode.get()
    cmd = {"Protect":"encrypt", "Open":"decrypt", "Create identity":"identity", "Export public key":"public"}[m]
    key = credential.get() if advanced.get() or cmd == "public" else ""
    if not destination.get() or (cmd in ("encrypt","decrypt") and not source.get()) or (cmd=="public" and not key):
        messagebox.showinfo("MY-QVAULT - ZETALVX", t("required"))
        return
    args = [str(ENGINE), cmd, "-out", destination.get(), "-pass-stdin"]
    if cmd in ("encrypt","decrypt"):
        args += ["-in", source.get()]
    if key:
        args += ["-recipient" if cmd == "encrypt" else "-identity", key]
    if cmd == "encrypt" and advanced.get() and compression.get():
        args.append("-gzip")
    secret = ""
    if cmd != "encrypt" or not key:
        new = cmd in ("encrypt","identity")
        p = PassphraseDialog(t("password") + " · " + (t("minimum") if new else t("private" if key else "archive"))).result
        if p is None:
            return
        secret = p + "\n"
        if new:
            q = PassphraseDialog(t("confirm")).result
            if q is None:
                return
            if len(p)<12 or p!=q:
                messagebox.showerror("MY-QVAULT - ZETALVX",t("match"))
                return
            secret += q + "\n"
    def worker():
        try:
            proc = subprocess.run(args, input=secret.encode(), capture_output=True,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            err = proc.stderr.decode(errors="replace").removeprefix("Confirm. ").strip()
            events.put((proc.returncode == 0, err))
        except OSError as exc:
            events.put((False, str(exc)))
    busy = True
    run_btn.state(["disabled"])
    set_controls(False)
    status_key = "working"
    status.set(t(status_key))
    bar.start()
    threading.Thread(target=worker, daemon=True).start()

def poll():
    global busy, status_key
    try:
        ok, msg = events.get_nowait()
    except queue.Empty:
        pass
    else:
        busy = False
        run_btn.state(["!disabled"])
        set_controls(True)
        bar.stop()
        status_key = "done" if ok else "failed"
        status.set(t(status_key))
        if not ok:
            messagebox.showerror(t("failed"), t("failed") + "\n\n" + msg)
    root.after(100, poll)

actions = {"Protect":"encrypt", "Open":"extract", "Create identity":"identity", "Export public key":"export"}
nav = dict(zip(actions, ("protect", "open", "identity", "export")))
buttons = {}
def select(m):
    if busy:
        return
    mode.set(m)
    render(True)

def set_controls(enabled):
    selector.configure(state="readonly" if enabled else "disabled")
    for button in buttons.values():
        button.configure(state="normal" if enabled else "disabled")
    for group in body.winfo_children():
        for widget in (group, *group.winfo_children()):
            if isinstance(widget,(ttk.Entry,ttk.Button,ttk.Checkbutton)):
                widget.state(["!disabled"] if enabled else ["disabled"])

for item in actions:
    btn = tk.Button(rail,text=item,wraplength=198,justify="left",anchor="w",padx=14,pady=9,relief="flat",bd=0,
                    font=("Segoe UI",10), activebackground="#404857",activeforeground="white",
                    command=lambda m=item:select(m))
    btn.pack(fill="x",padx=8,pady=2)
    buttons[item] = btn
credits = tk.Frame(rail, bg="#202631")
credits.pack(side="bottom", anchor="w", padx=18, pady=16)
author = tk.Label(credits, text="", bg="#202631", fg="white")
author.pack(anchor="w")
for caption, url in (("YouTube · @zetalvx", "https://www.youtube.com/@zetalvx"), ("zetalvx.com", "https://zetalvx.com")):
    link = tk.Button(credits, text=caption, fg="#edc780", bg="#202631", cursor="hand2",
                     bd=0, relief="flat", command=lambda u=url: webbrowser.open(u))
    link.pack(anchor="w")
lang_panel = tk.Frame(rail, bg="#202631")
lang_panel.pack(fill="x", padx=16, pady=(12, 4))
lang_label = tk.Label(lang_panel, bg="#202631", fg="white")
lang_label.pack(anchor="w")
selector = ttk.Combobox(lang_panel, values=list(names), state="readonly", width=16)
selector.set(t("name"))
selector.pack(fill="x")
selector.bind("<<ComboboxSelected>>", switch_language)
heading = ttk.Label(panel,font=("Segoe UI",21,"bold"))
heading.pack(anchor="w",pady=(0,16))
body = ttk.Frame(panel)
body.pack(fill="both", expand=True)
run_btn = ttk.Button(panel, text="Create archive", style="Action.TButton", command=execute)
run_btn.pack(anchor="e")
bar = ttk.Progressbar(panel, mode="indeterminate")
bar.pack(fill="x", pady=6)
ttk.Label(panel, textvariable=status).pack(anchor="w")
root.protocol("WM_DELETE_WINDOW", lambda: messagebox.showinfo("MY-QVAULT - ZETALVX",t("wait")) if busy else root.destroy())
render()
poll()
root.mainloop()
