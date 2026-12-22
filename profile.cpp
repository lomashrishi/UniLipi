// Optional x64 TSF selector. No text access, keyboard callbacks or file I/O.
// The desktop engine checks a presence flag for the focused Windows thread.
#include <windows.h>
#include <msctf.h>
#include <strsafe.h>

static const GUID service = {0x546027ea,0xe335,0x476b,{0x8e,0x78,0xe3,0x45,0x11,0xa7,0x1a,0xcd}};
static const GUID profile = {0x13b2bd35,0x0902,0x4afe,{0xb2,0x7c,0xf5,0x07,0x3e,0x19,0xf3,0x07}};
static const GUID keyboard = {0x34745c63,0xb2f0,0x4784,{0x8b,0x67,0x5e,0x12,0xc8,0x70,0x1a,0x31}};
static const GUID profiles = {0x33c53a50,0xf456,0x4884,{0xb0,0x49,0x85,0xfd,0x64,0x3e,0xcf,0xed}};
static const GUID categories = {0xa4b544a1,0x438d,0x4b41,{0x93,0x25,0x86,0x95,0x23,0xe2,0xd6,0xc7}};
static const LANGID language = 0x4009; // English (India), Roman input
static HMODULE module;
static LONG refs;
extern "C" BOOL WINAPI DllMain(HMODULE h,DWORD reason,LPVOID) {
    if(reason==DLL_PROCESS_ATTACH) module=h;
    return TRUE;
}
#define API_FN extern "C" __declspec(dllexport) HRESULT WINAPI

class Selector final: public ITfTextInputProcessor {
    LONG count=1;
    HANDLE selected=nullptr;
public:
    Selector(){InterlockedIncrement(&refs);}
    HRESULT WINAPI QueryInterface(REFIID id,void **out) override {
        if(!out) return E_POINTER;
        *out=nullptr;
        if(id!=IID_IUnknown && id!=__uuidof(ITfTextInputProcessor)) return E_NOINTERFACE;
        *out=static_cast<ITfTextInputProcessor*>(this);
        AddRef();
        return S_OK;
    }
    ULONG WINAPI AddRef() override {return InterlockedIncrement(&count);}
    ULONG WINAPI Release() override {
        ULONG left=InterlockedDecrement(&count);
        if(!left){Deactivate(); delete this; InterlockedDecrement(&refs);}
        return left;
    }
    HRESULT WINAPI Activate(ITfThreadMgr*,TfClientId) override {
        if(selected) return S_OK;
        wchar_t name[90];
        StringCchPrintfW(name,90,L"Local\\UniLipi.546027ea.%lu",GetCurrentThreadId());
        selected=CreateEventW(nullptr,TRUE,TRUE,name);
        return selected ? S_OK : HRESULT_FROM_WIN32(GetLastError());
    }
    HRESULT WINAPI Deactivate() override {
        if(selected){CloseHandle(selected);selected=nullptr;}
        return S_OK;
    }
};

class Factory final: public IClassFactory {
public:
    HRESULT WINAPI QueryInterface(REFIID id,void **out) override {
        if(!out) return E_POINTER;
        *out=nullptr;
        if(id!=IID_IUnknown && id!=IID_IClassFactory) return E_NOINTERFACE;
        *out=static_cast<IClassFactory*>(this);
        AddRef();
        return S_OK;
    }
    ULONG WINAPI AddRef() override {return InterlockedIncrement(&refs);}
    ULONG WINAPI Release() override {return InterlockedDecrement(&refs);}
    HRESULT WINAPI LockServer(BOOL lock) override {if(lock) AddRef();else Release();return S_OK;}
    HRESULT WINAPI CreateInstance(IUnknown *outer,REFIID id,void **out) override {
        if(!out) return E_POINTER;
        *out=nullptr;
        if(outer) return CLASS_E_NOAGGREGATION;
        auto obj=new Selector();
        auto hr=obj->QueryInterface(id,out);
        obj->Release();
        return hr;
    }
};
static Factory factory;
API_FN DllGetClassObject(REFCLSID id,REFIID iid,void **out) {
    return id==service ? factory.QueryInterface(iid,out) : CLASS_E_CLASSNOTAVAILABLE;
}
API_FN DllCanUnloadNow(){return InterlockedCompareExchange(&refs,0,0)==0 ? S_OK : S_FALSE;}

static HRESULT configure(bool add){
    ITfInputProcessorProfileMgr *mgr=nullptr;
    ITfCategoryMgr *cat=nullptr;
    HRESULT hr=CoCreateInstance(profiles,nullptr,CLSCTX_INPROC_SERVER,IID_PPV_ARGS(&mgr));
    if(FAILED(hr)) return hr;
    hr=CoCreateInstance(categories,nullptr,CLSCTX_INPROC_SERVER,IID_PPV_ARGS(&cat));
    if(SUCCEEDED(hr)){
        if(add){
            wchar_t path[MAX_PATH];
            DWORD len=GetModuleFileNameW(module,path,MAX_PATH);
            if(!len || len>=MAX_PATH) hr=E_FAIL;
            else {
                auto slash=wcsrchr(path,L'\\');
                if(!slash) hr=E_FAIL;
                else hr=StringCchCopyW(slash+1,MAX_PATH-(slash+1-path),L"UniLipi_All_In_One.exe");
            }
            if(SUCCEEDED(hr)) hr=cat->RegisterCategory(service,keyboard,service);
            if(SUCCEEDED(hr)){
                const wchar_t label[]=L"UniLipi";
                hr=mgr->RegisterProfile(service,language,profile,label,7,path,lstrlenW(path),0,nullptr,0,TRUE,0);
                if(FAILED(hr)) cat->UnregisterCategory(service,keyboard,service);
            }
        }else{
            hr=mgr->UnregisterProfile(service,language,profile,0);
            cat->UnregisterCategory(service,keyboard,service);
        }
        cat->Release();
    }
    mgr->Release();
    return hr;
}
// Setup owns the COM class entry and removes it after unregistering the profile.
API_FN DllRegisterServer(){return configure(true);}
API_FN DllUnregisterServer(){return configure(false);}
