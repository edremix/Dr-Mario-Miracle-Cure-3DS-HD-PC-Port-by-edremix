/* SPDX-License-Identifier: GPL-2.0-or-later
 * Opt-in portable adapter. The original installed launch path is unchanged.
 * Citra Qt 2104 selects its existing, unshipped Emu/user portable folder.
 */
#include <commdlg.h>
#include <stdint.h>
#include <string.h>
#include <wctype.h>

#define PCAP 32768
static wchar_t p_data[PCAP],p_game[PCAP],p_exe[PCAP],p_config[PCAP];
static wchar_t p_line[PCAP],p_target[PCAP];
static int p_quiet;

static int PManaged(void) {
    wchar_t value[8]={0};
    return GetEnvironmentVariableW(L"RECOMPLAUNCHER",value,8)==1 && value[0]==L'1';
}

static int PExists(const wchar_t *path) {
    return GetFileAttributesW(path)!=INVALID_FILE_ATTRIBUTES;
}
static int PDir(const wchar_t *path) {
    int result=SHCreateDirectoryExW(NULL,path,NULL);
    return result==ERROR_SUCCESS || result==ERROR_ALREADY_EXISTS || result==ERROR_FILE_EXISTS;
}
static const wchar_t *POption(LPWSTR *args,int count,const wchar_t *name) {
    size_t n=wcslen(name);
    for(int i=1;args && i<count;i++) {
        if(!wcscmp(args[i],name))return i+1<count ? args[i+1] : L"";
        if(!wcsncmp(args[i],name,n) && args[i][n]==L'=')return args[i]+n+1;
    }
    return NULL;
}
static int PortableRequested(const wchar_t *base,LPWSTR *args,int count) {
    wchar_t marker[PCAP];
    swprintf_s(marker,PCAP,L"%s\\portable.txt",base);
    return PManaged() ||
        POption(args,count,L"--game")!=NULL || PExists(marker);
}
static int PError(int code,const wchar_t *message) {
    /* RecompLauncher displays exit_codes; do not block it with a second dialog. */
    if(!p_quiet)
        MessageBoxW(NULL,message,L"Dr. Mario HD - Portable",MB_OK|MB_ICONERROR);
    return code;
}
static int PAbsolute(const wchar_t *source,wchar_t *out) {
    DWORD length=GetFullPathNameW(source,PCAP,out,NULL);
    if(!length || length>=PCAP || !out[0])return 0;
    size_t n=wcslen(out);
    while(n>3 && (out[n-1]==L'\\' || out[n-1]==L'/'))out[--n]=0;
    return 1;
}
static int PRom(const wchar_t *path) {
    /* Same NCSD/NCCH header and title-ID check as Setup.cs:ValidateRom. */
    HANDLE file=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);
    if(file==INVALID_HANDLE_VALUE)return 0;
    unsigned char header[512];DWORD read=0;LARGE_INTEGER size,offset;int ok=0;
    if(!GetFileSizeEx(file,&size) || size.QuadPart<512 || size.QuadPart>1073741824LL)goto done;
    if(!ReadFile(file,header,512,&read,NULL) || read!=512)goto done;
    if(!memcmp(header+256,"NCSD",4)) {
        uint32_t partition;memcpy(&partition,header+288,4);offset.QuadPart=(LONGLONG)partition*512;
        if(offset.QuadPart<512 || offset.QuadPart+512>size.QuadPart)goto done;
        if(!SetFilePointerEx(file,offset,NULL,FILE_BEGIN) || !ReadFile(file,header,512,&read,NULL) || read!=512)goto done;
    }
    if(!memcmp(header+256,"NCCH",4)) {
        uint64_t id;memcpy(&id,header+280,8);ok=id==0x000400000013BB00ULL;
    }
done:
    CloseHandle(file);return ok;
}

static int PDefaults(const wchar_t *base) {
    wchar_t defaults[PCAP],sections[8192],keys[16384],value[4096],existing[4096];
    swprintf_s(defaults,PCAP,L"%s\\Defaults\\qt-config.ini",base);
    if(!PExists(defaults))return 0;
    DWORD n=GetPrivateProfileSectionNamesW(sections,8192,defaults);
    if(n>=8190)return 0;
    for(wchar_t *section=sections;*section;section+=wcslen(section)+1) {
        n=GetPrivateProfileStringW(section,NULL,L"",keys,16384,defaults);
        if(n>=16382)return 0;
        for(wchar_t *key=keys;*key;key+=wcslen(key)+1) {
            GetPrivateProfileStringW(section,key,L"__missing__",existing,4096,p_config);
            if(!wcscmp(existing,L"__missing__")) {
                GetPrivateProfileStringW(section,key,L"",value,4096,defaults);
                if(!WritePrivateProfileStringW(section,key,value,p_config))return 0;
            }
        }
    }
    return 1;
}
static int PWrite(const wchar_t *section,const wchar_t *key,const wchar_t *value) {
    return WritePrivateProfileStringW(section,key,value,p_config)!=0;
}
static int PortableMain(const wchar_t *base,LPWSTR *args,int count,int settings,int about,int validate) {
    p_quiet=validate || PManaged();
    if(about) {
        MessageBoxW(NULL,L"Dr. Mario Miracle Cure 3DS HD PC-Port by edremix\nPortable Windows edition - RecompLauncher support",
            L"About Dr. Mario HD",MB_OK|MB_ICONINFORMATION);return 0;
    }
    const wchar_t *game=POption(args,count,L"--game");
    swprintf_s(p_data,PCAP,L"%s\\Emu\\user",base);
    if(!PDir(p_data))return PError(4,L"The portable user folder is not writable.");
    if(game) {
        if(!*game || !PAbsolute(game,p_game))return PError(2,L"Pick your Dr. Mario ROM again on the game's RecompLauncher page.");
    } else {
        swprintf_s(p_game,PCAP,L"%s\\Game\\DrMario.3ds",base);
        if(!PExists(p_game) && !settings && !validate) {
            p_game[0]=0;OPENFILENAMEW picker={0};picker.lStructSize=sizeof picker;
            picker.lpstrFilter=L"Dr. Mario ROM (*.3ds;*.cci;*.cxi)\0*.3ds;*.cci;*.cxi\0\0";
            picker.lpstrFile=p_game;picker.nMaxFile=PCAP;
            picker.Flags=OFN_FILEMUSTEXIST|OFN_NOCHANGEDIR;
            if(!GetOpenFileNameW(&picker))return 0;
        }
    }
    if(!settings && !PExists(p_game))return PError(2,L"The ROM could not be found. Pick your copy again.");
    if(!settings && !PRom(p_game))return PError(3,L"Choose a Citra-readable .3ds, .cci or .cxi dump of Dr. Mario: Miracle Cure (title ID 000400000013BB00).");
    swprintf_s(p_exe,PCAP,L"%s\\Emu\\citra-qt.exe",base);
    swprintf_s(p_target,PCAP,L"%s\\maintenancetool.exe",base);
    if(!PExists(p_exe) || PExists(p_target))return PError(5,L"Use the ROM-free portable ZIP with its bundled Citra runtime and no maintenance tool.");

    /* One active session per installation, including configuration initialization. */
    unsigned long hash=2166136261UL;
    for(const wchar_t *p=base;*p;p++)hash=(hash^(unsigned long)towlower(*p))*16777619UL;
    wchar_t name[80];swprintf_s(name,80,L"Local\\DrMarioHD-%08lx",hash);
    HANDLE mutex=CreateMutexW(NULL,FALSE,name);
    if(!mutex)return PError(4,L"The portable session could not be locked.");
    DWORD wait=WaitForSingleObject(mutex,0);int result=4;
    if(wait!=WAIT_OBJECT_0 && wait!=WAIT_ABANDONED) {
        CloseHandle(mutex);return PError(4,L"Close this installation's game before opening another session.");
    }
    swprintf_s(p_target,PCAP,L"%s\\config",p_data);if(!PDir(p_target))goto done;
    swprintf_s(p_target,PCAP,L"%s\\load\\mods\\000400000013BB00",p_data);if(!PDir(p_target))goto done;
    swprintf_s(p_target,PCAP,L"%s\\log",p_data);if(!PDir(p_target))goto done;
    swprintf_s(p_config,PCAP,L"%s\\config\\qt-config.ini",p_data);
    if(!PDefaults(base))goto done;
    /* No paths inherited from installed editions, and no old save migration. */
    if(!PWrite(L"Data%20Storage",L"use_custom_storage",L"false") ||
       !PWrite(L"Data%20Storage",L"use_custom_storage\\default",L"false") ||
       !PWrite(L"Data%20Storage",L"nand_directory",L"") ||
       !PWrite(L"Data%20Storage",L"sdmc_directory",L"") ||
       !PWrite(L"UI",L"Updater\\check_for_update_on_start",L"false") ||
       !PWrite(L"UI",L"Updater\\check_for_update_on_start\\default",L"false") ||
       !PWrite(L"UI",L"Updater\\update_on_close",L"false") ||
       !PWrite(L"UI",L"Updater\\update_on_close\\default",L"false"))goto done;
    if(validate){result=0;goto done;}
    const wchar_t *window=L" -f";
    for(int i=1;i<count;i++) {
        if(!wcscmp(args[i],L"--fullscreen"))window=L" -f";
        if(!wcscmp(args[i],L"--windowed"))window=L" -w";
    }
    if(settings)swprintf_s(p_line,PCAP,L"\"%s\"",p_exe);
    else if(swprintf_s(p_line,PCAP,L"\"%s\"%s -g \"%s\"",p_exe,window,p_game)<0)goto done;
    STARTUPINFOW startup={0};startup.cb=sizeof startup;PROCESS_INFORMATION process={0};
    if(!CreateProcessW(p_exe,p_line,NULL,NULL,FALSE,0,NULL,base,&startup,&process)){result=5;goto done;}
    CloseHandle(process.hThread);WaitForSingleObject(process.hProcess,INFINITE);
    DWORD code=0;GetExitCodeProcess(process.hProcess,&code);CloseHandle(process.hProcess);result=(int)code;
done:
    ReleaseMutex(mutex);CloseHandle(mutex);
    if(result==4)return PError(4,L"The portable user folder could not be initialized. Use a short writable library path.");
    if(result==5)return PError(5,L"Citra could not be started. Check the portable runtime files.");
    return result;
}
