#define UNICODE
#define _UNICODE
#include <windows.h>
#include <shellapi.h>
#include <shlobj.h>
#include <wchar.h>
#include "portable.h"

int WINAPI wWinMain(HINSTANCE instance,HINSTANCE previous,PWSTR command,int show) {
    (void)instance;(void)previous;(void)command;(void)show;
    wchar_t base[32768],exe[32768],game[32768],line[32768];
    DWORD size=GetModuleFileNameW(NULL,base,32768);
    if(!size || size>=32768)return 1;
    wchar_t *slash=wcsrchr(base,L'\\');if(!slash)return 1;*slash=0;
    if(swprintf_s(exe,32768,L"%s\\Emu\\citra-qt.exe",base)<0 ||
       swprintf_s(game,32768,L"%s\\Game\\DrMario.3ds",base)<0)return 1;
    int count=0;LPWSTR *args=CommandLineToArgvW(GetCommandLineW(),&count);
    int settings=0,about=0,validate=0,windowed=0;
    for(int i=1;args && i<count;i++) {
        if(!wcscmp(args[i],L"--settings") || !wcscmp(args[i],L"--einstellungen"))settings=1;
        if(!wcscmp(args[i],L"--about"))about=1;
        if(!wcscmp(args[i],L"--validate"))validate=1;
        if(!wcscmp(args[i],L"--windowed"))windowed=1;
    }
    if(PortableRequested(base,args,count)) {
        int result=PortableMain(base,args,count,settings,about,validate);
        if(args)LocalFree(args);
        return result;
    }
    if(args)LocalFree(args);
    if(about){MessageBoxW(NULL,L"Dr. Mario Miracle Cure 3DS HD PC-Port by edremix\nRelease 1.1.3\nCitra-based Windows edition with HD textures.",L"About - Dr. Mario Miracle Cure 3DS HD PC-Port by edremix",MB_OK|MB_ICONINFORMATION);return 0;}
    if(GetFileAttributesW(exe)==INVALID_FILE_ATTRIBUTES || GetFileAttributesW(game)==INVALID_FILE_ATTRIBUTES) {
        MessageBoxW(NULL,L"The installation is incomplete. Please run the installer again. The Emu and Game folders must be next to DrMario.exe.",L"Dr. Mario Miracle Cure 3DS HD PC-Port by edremix",MB_OK|MB_ICONERROR);return 1;
    }
    if(validate)return 0;
    if(settings)swprintf_s(line,32768,L"\"%s\"",exe);
    else swprintf_s(line,32768,L"\"%s\" %s \"%s\"",exe,windowed?L"-w":L"-f",game);

    // Citra's save filenames exceed MAX_PATH in deeply nested extracted folders.
    wchar_t documents[MAX_PATH],data[MAX_PATH],config[32768],path[MAX_PATH];
    if(FAILED(SHGetFolderPathW(NULL,CSIDL_PERSONAL,NULL,SHGFP_TYPE_CURRENT,documents)))return 2;
    if(swprintf_s(data,MAX_PATH,L"%s/Codex/DrMario-Daten",documents)<0)return 2;
    for(wchar_t *p=data;*p;p++)if(*p==L'\\')*p=L'/';
    SHCreateDirectoryExW(NULL,data,NULL);
    swprintf_s(config,32768,L"%s\\Emu\\user\\config\\qt-config.ini",base);
    if(!WritePrivateProfileStringW(L"Data%20Storage",L"use_custom_storage",L"true",config))return 2;
    WritePrivateProfileStringW(L"Data%20Storage",L"use_custom_storage\\default",L"false",config);
    swprintf_s(path,MAX_PATH,L"%s/nand/",data);SHCreateDirectoryExW(NULL,path,NULL);
    WritePrivateProfileStringW(L"Data%20Storage",L"nand_directory",path,config);
    WritePrivateProfileStringW(L"Data%20Storage",L"nand_directory\\default",L"false",config);
    swprintf_s(path,MAX_PATH,L"%s/sdmc/",data);SHCreateDirectoryExW(NULL,path,NULL);
    WritePrivateProfileStringW(L"Data%20Storage",L"sdmc_directory",path,config);
    WritePrivateProfileStringW(L"Data%20Storage",L"sdmc_directory\\default",L"false",config);

    STARTUPINFOW startup={0};startup.cb=sizeof startup;
    PROCESS_INFORMATION process={0};
    if(!CreateProcessW(exe,line,NULL,NULL,FALSE,0,NULL,base,&startup,&process)) {
        wchar_t message[256];swprintf_s(message,256,L"Citra could not be started (Windows error %lu).",GetLastError());
        MessageBoxW(NULL,message,L"Dr. Mario Miracle Cure 3DS HD PC-Port by edremix",MB_OK|MB_ICONERROR);return 1;
    }
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess,INFINITE);
    DWORD result=0;GetExitCodeProcess(process.hProcess,&result);CloseHandle(process.hProcess);return (int)result;
}
