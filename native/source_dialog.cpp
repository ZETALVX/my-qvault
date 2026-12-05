// Windows Common Item Dialog. The extra command accepts the folder being viewed.
#include <windows.h>
#include <shobjidl.h>

template<class T> struct ComPtr {
    T* p = nullptr;
    ~ComPtr() { if (p) p->Release(); }
    T* operator->() const { return p; }
};

static constexpr DWORD UseCurrentFolder = 1001;

class Events final : public IFileDialogEvents, public IFileDialogControlEvents {
    LONG refs = 1;
    IFileDialog* dialog; // Borrowed until Unadvise returns.
    PWSTR* result;
public:
    Events(IFileDialog* owner, PWSTR* out) : dialog(owner), result(out) {}
    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID id, void** out) override {
        if (!out) return E_POINTER;
        *out = nullptr;
        if (id == IID_IUnknown || id == IID_IFileDialogEvents)
            *out = static_cast<IFileDialogEvents*>(this);
        else if (id == IID_IFileDialogControlEvents)
            *out = static_cast<IFileDialogControlEvents*>(this);
        else return E_NOINTERFACE;
        AddRef();
        return S_OK;
    }
    // Stack-owned with one reference retained by the caller throughout Show.
    ULONG STDMETHODCALLTYPE AddRef() override { return InterlockedIncrement(&refs); }
    ULONG STDMETHODCALLTYPE Release() override { return InterlockedDecrement(&refs); }

    HRESULT STDMETHODCALLTYPE OnButtonClicked(IFileDialogCustomize*, DWORD id) override {
        if (id != UseCurrentFolder) return S_OK;
        ComPtr<IShellItem> folder;
        HRESULT hr = dialog->GetFolder(&folder.p);
        if (SUCCEEDED(hr)) hr = folder->GetDisplayName(SIGDN_FILESYSPATH, result);
        if (FAILED(hr)) { MessageBeep(MB_ICONWARNING); return S_OK; }
        hr = dialog->Close(S_OK);
        if (FAILED(hr)) { CoTaskMemFree(*result); *result = nullptr; }
        return hr;
    }
    HRESULT STDMETHODCALLTYPE OnFolderChange(IFileDialog* d) override {
        ComPtr<IShellItem> item;
        SFGAOF flags = 0;
        if (SUCCEEDED(d->GetFolder(&item.p)))
            item->GetAttributes(SFGAO_FILESYSTEM, &flags);
        ComPtr<IFileDialogCustomize> ui;
        if (SUCCEEDED(d->QueryInterface(IID_PPV_ARGS(&ui.p))))
            ui->SetControlState(UseCurrentFolder, (flags & SFGAO_FILESYSTEM) ? CDCS_ENABLEDVISIBLE : CDCS_VISIBLE);
        return S_OK;
    }
    HRESULT STDMETHODCALLTYPE OnFileOk(IFileDialog*) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE OnFolderChanging(IFileDialog*, IShellItem*) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE OnSelectionChange(IFileDialog*) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE OnTypeChange(IFileDialog*) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE OnShareViolation(IFileDialog*, IShellItem*, FDE_SHAREVIOLATION_RESPONSE* r) override { *r = FDESVR_DEFAULT; return S_OK; }
    HRESULT STDMETHODCALLTYPE OnOverwrite(IFileDialog*, IShellItem*, FDE_OVERWRITE_RESPONSE* r) override { *r = FDEOR_DEFAULT; return S_OK; }
    HRESULT STDMETHODCALLTYPE OnItemSelected(IFileDialogCustomize*, DWORD, DWORD) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE OnCheckButtonToggled(IFileDialogCustomize*, DWORD, BOOL) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE OnControlActivating(IFileDialogCustomize*, DWORD) override { return S_OK; }
};

static HRESULT show(HWND owner, PCWSTR initial, PCWSTR title, PCWSTR label, PWSTR* result) {
    ComPtr<IFileOpenDialog> dialog;
    HRESULT hr = CoCreateInstance(CLSID_FileOpenDialog, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&dialog.p));
    if (FAILED(hr)) return hr;
    FILEOPENDIALOGOPTIONS options;
    if (FAILED(hr = dialog->GetOptions(&options))) return hr;
    if (FAILED(hr = dialog->SetOptions(options | FOS_FORCEFILESYSTEM | FOS_FILEMUSTEXIST | FOS_NOCHANGEDIR))) return hr;
    dialog->SetTitle(title);
    if (initial && *initial) {
        ComPtr<IShellItem> location;
        if (SUCCEEDED(SHCreateItemFromParsingName(initial, nullptr, IID_PPV_ARGS(&location.p))))
            dialog->SetFolder(location.p);
    }
    ComPtr<IFileDialogCustomize> ui;
    if (FAILED(hr = dialog->QueryInterface(IID_PPV_ARGS(&ui.p)))) return hr;
    if (FAILED(hr = ui->AddPushButton(UseCurrentFolder, label))) return hr;
    ui->MakeProminent(UseCurrentFolder);
    Events events(dialog.p, result);
    DWORD cookie;
    if (FAILED(hr = dialog->Advise(&events, &cookie))) return hr;
    hr = dialog->Show(owner);
    dialog->Unadvise(cookie);
    if (FAILED(hr) || *result) return hr;
    ComPtr<IShellItem> file;
    if (FAILED(hr = dialog->GetResult(&file.p))) return hr;
    return file->GetDisplayName(SIGDN_FILESYSPATH, result);
}

extern "C" __declspec(dllexport) HRESULT WINAPI ChooseSource(HWND owner, PCWSTR initial, PCWSTR title, PCWSTR label, PWSTR* result) {
    if (!result) return E_POINTER;
    *result = nullptr;
    HRESULT hr = CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED);
    if (FAILED(hr)) return hr;
    hr = show(owner, initial, title, label, result);
    CoUninitialize();
    return hr;
}
