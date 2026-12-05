"""Desktop system pickers. Each call returns one filesystem path or an empty string."""
import os
from pathlib import Path
from tkinter import filedialog


def _windows_source(parent, folder, title, folder_label):
    import ctypes as c
    from ctypes import wintypes as w

    dll = c.WinDLL(str(Path(__file__).with_name("source_dialog.dll")))
    pick = dll.ChooseSource
    pick.argtypes = [w.HWND, w.LPCWSTR, w.LPCWSTR, w.LPCWSTR, c.POINTER(c.c_void_p)]
    pick.restype = c.c_int32
    owner = int(parent.tk.call("wm", "frame", parent._w), 0)
    value = c.c_void_p()
    free = c.windll.ole32.CoTaskMemFree
    free.argtypes = [c.c_void_p]
    free.restype = None
    try:
        hr = pick(owner, folder, title, folder_label, c.byref(value))
        if hr & 0xFFFFFFFF == 0x800704C7:  # ERROR_CANCELLED
            return ""
        if hr < 0:
            raise OSError(f"{title} (HRESULT 0x{hr & 0xffffffff:08X})")
        return c.wstring_at(value) if value.value else ""
    finally:
        if value.value:
            free(value)


def pick_path(parent, kind, t, *, current="", title="", extension=""):
    path = Path(current).expanduser().absolute() if current else None
    folder = str(path if path.is_dir() else path.parent) if path else None
    title = title or t("source")
    if os.name == "nt":
        if kind == "source":
            return _windows_source(parent, folder, title, t("use_folder"))
        options = dict(parent=parent, title=title)
        if folder:
            options["initialdir"] = folder
        if kind == "folder":
            return filedialog.askdirectory(mustexist=True, **options)
        if extension:
            options["filetypes"] = [(extension, "*" + extension), ("*.*", "*.*")]
        if kind == "save":
            if path:
                options["initialfile"] = path.name
            return filedialog.asksaveasfilename(defaultextension=extension, **options)
        return filedialog.askopenfilename(**options)

    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, Gdk
    actions = {"source": Gtk.FileChooserAction.OPEN, "file": Gtk.FileChooserAction.OPEN,
               "folder": Gtk.FileChooserAction.SELECT_FOLDER, "save": Gtk.FileChooserAction.SAVE}
    dialog = Gtk.FileChooserDialog(title=title, action=actions[kind])
    dialog.set_modal(True)
    dialog.add_button(t("cancel"), Gtk.ResponseType.CANCEL)
    if kind == "source":
        dialog.add_button(t("use_folder"), 101)
    dialog.add_button(t({"source": "open", "file": "open", "folder": "choose", "save": "save"}[kind]), Gtk.ResponseType.ACCEPT)
    dialog.set_default_response(Gtk.ResponseType.ACCEPT)
    dialog.set_local_only(True)
    if folder:
        dialog.set_current_folder(folder)
    if kind == "save" and path:
        dialog.set_current_name(path.name)
    if extension:
        for pattern in ("*" + extension, "*"):
            rule = Gtk.FileFilter()
            rule.set_name(pattern)
            rule.add_pattern(pattern)
            dialog.add_filter(rule)
    try:
        dialog.realize()
        # Establish native ownership across the Tk and GTK toolkits on X11.
        if parent.tk.call("tk", "windowingsystem") == "x11":
            from gi.repository import GdkX11
            display = dialog.get_display()
            if isinstance(display, GdkX11.X11Display):
                owner = GdkX11.X11Window.foreign_new_for_display(display, parent.winfo_id())
                if owner:
                    dialog.get_window().set_transient_for(owner)
        response = dialog.run()
        if response == 101:
            return dialog.get_current_folder() or ""
        if response != Gtk.ResponseType.ACCEPT:
            return ""
        result = dialog.get_filename() or ""
        if kind == "save" and result and extension and not Path(result).suffix:
            result += extension
        return result
    finally:
        dialog.destroy()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
