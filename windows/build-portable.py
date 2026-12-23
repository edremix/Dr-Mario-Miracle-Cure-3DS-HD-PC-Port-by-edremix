"""Build the ROM-free Windows portable release; never run the old installer.

Requires Python 3, MSVC x64 Build Tools and a Windows 10/11 SDK. Runtime, HD
textures and corresponding Citra source are explicit, separately supplied inputs.
Only the portable artifact is intended for RecompLauncher.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DENIED = {'.3ds', '.cci', '.cxi', '.cia', '.nds', '.iso', '.jks', '.keystore', '.p12', '.keys'}


def audit_file(path):
    if path.suffix.lower() in DENIED or path.name.lower() in {'signing.json', 'aes_keys.txt', 'seeddb.bin'}:
        raise ValueError(f'Game or private material must not be packaged: {path.name}')
    with path.open('rb') as stream:
        header = stream.read(512)
    if header[256:260] in (b'NCCH', b'NCSD'):
        raise ValueError(f'A ROM header was found in {path.name}')


def compile_launcher(destination):
    tools = Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)'))
    vswhere = tools / 'Microsoft Visual Studio/Installer/vswhere.exe'
    installation = subprocess.check_output([
        str(vswhere), '-latest', '-products', '*', '-requires',
        'Microsoft.VisualStudio.Component.VC.Tools.x86.x64', '-property', 'installationPath'
    ], text=True).strip()
    if not installation:
        raise RuntimeError('Install the Visual Studio C++ x64 Build Tools first.')
    versions = Path(installation) / 'VC/Tools/MSVC'
    msvc = max(versions.iterdir(), key=lambda p: tuple(map(int, p.name.split('.'))))
    sdk = tools / 'Windows Kits/10'
    sdkver = max((p.name for p in (sdk / 'Include').iterdir() if (p / 'um/windows.h').is_file()),
                 key=lambda s: tuple(map(int, s.split('.'))))
    with tempfile.TemporaryDirectory(prefix='drmario-build-') as temporary:
        build = Path(temporary)
        for name in ('launcher.c', 'portable.h', 'launcher.rc', 'DrMario.ico'):
            shutil.copyfile(ROOT / 'windows' / name, build / name)
        subprocess.run([str(sdk / f'bin/{sdkver}/x64/rc.exe'), '/nologo',
                        '/I' + str(sdk / f'Include/{sdkver}/um'),
                        '/I' + str(sdk / f'Include/{sdkver}/shared'),
                        '/fo', 'launcher.res', 'launcher.rc'], cwd=build, check=True)
        command = [str(msvc / 'bin/Hostx64/x64/cl.exe'), '/nologo', '/W4', '/WX', '/O2', '/MT']
        for include in (msvc / 'include', sdk / f'Include/{sdkver}/ucrt',
                        sdk / f'Include/{sdkver}/shared', sdk / f'Include/{sdkver}/um'):
            command.append('/I' + str(include))
        command += ['launcher.c', 'launcher.res', '/Fe:DrMario.exe', '/link', '/SUBSYSTEM:WINDOWS',
                    'user32.lib', 'shell32.lib', 'comdlg32.lib',
                    '/LIBPATH:' + str(msvc / 'lib/x64'),
                    '/LIBPATH:' + str(sdk / f'Lib/{sdkver}/ucrt/x64'),
                    '/LIBPATH:' + str(sdk / f'Lib/{sdkver}/um/x64')]
        subprocess.run(command, cwd=build, check=True)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(build / 'DrMario.exe', destination)


def build(args):
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for path in (args.runtime / 'citra-qt.exe', args.citra_source):
        if not path.is_file():
            raise FileNotFoundError(path)
    # Inspect corresponding native source rather than silently embedding a game archive.
    with tarfile.open(args.citra_source) as native:
        for item in native.getmembers():
            if Path(item.name).suffix.lower() in DENIED:
                raise ValueError('Forbidden file in the corresponding Citra source: ' + item.name)
    with tempfile.TemporaryDirectory(prefix='drmario-package-') as temporary:
        stage = Path(temporary)
        compile_launcher(stage / 'DrMario.exe')
        for path in sorted(args.runtime.rglob('*')):
            if not path.is_file():
                continue
            relative = path.relative_to(args.runtime)
            # Explicit runtime allowlist. No user folder, maintenance tool, game,
            # updater, installer, personal settings, saves or signing material.
            allowed = (len(relative.parts) == 1 and
                       (path.suffix.lower() == '.dll' or path.name in
                        {'citra-qt.exe', 'qt.conf', 'license.txt', 'README.md'}))
            allowed |= relative.parts[0] == 'plugins' and path.suffix.lower() == '.dll'
            if allowed:
                audit_file(path)
                target = stage / 'Emu' / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        textures = sorted(args.textures.rglob('*.png'))
        if len(textures) != 428:
            raise ValueError(f'Expected the complete 428-file HD pack; found {len(textures)}')
        for path in textures:
            target = stage / 'Emu/user/load/textures' / path.relative_to(args.textures)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        (stage / 'Defaults').mkdir()
        shutil.copyfile(ROOT / 'windows/portable-defaults.ini', stage / 'Defaults/qt-config.ini')
        shutil.copyfile(ROOT / 'recomplauncher.json', stage / 'recomplauncher.json')
        shutil.copyfile(ROOT / 'LICENSE-Citra.txt', stage / 'LICENSE-Citra.txt')
        (stage / 'portable.txt').write_text('Portable Windows edition; data stays in Emu/user.\n')
        for path in [ROOT / 'README.md', *sorted((ROOT / 'docs').rglob('*'))]:
            if path.is_file():
                target = stage / path.relative_to(ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        sources = stage / 'Sources'
        sources.mkdir()
        for name in ('launcher.c', 'portable.h', 'launcher.rc', 'DrMario.ico',
                     'portable-defaults.ini', 'build-portable.py'):
            shutil.copyfile(ROOT / 'windows' / name, sources / name)
        shutil.copyfile(args.citra_source, sources / args.citra_source.name)
        archive = output / f'DrMario-HD-PC-Port-{args.version}-Windows-x64.zip'
        with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as package:
            for path in sorted(stage.rglob('*')):
                if path.is_file():
                    audit_file(path)
                    package.write(path, path.relative_to(stage).as_posix())
        with zipfile.ZipFile(archive) as package:
            assert package.testzip() is None
            names = package.namelist()
            assert 'recomplauncher.json' in names and 'DrMario.exe' in names
            assert not any(n.startswith(('recompdata/', 'Emu/user/config/', 'Emu/user/sdmc/', 'Emu/user/nand/', 'Emu/user/log/', 'Emu/user/shaders/')) for n in names)
    artifacts = [archive]
    if args.android_apk:
        audit_file(args.android_apk)
        with zipfile.ZipFile(args.android_apk) as apk:
            assert apk.testzip() is None
            assert any(n.startswith('lib/arm64-v8a/') for n in apk.namelist())
            for name in apk.namelist():
                if Path(name).suffix.lower() in DENIED:
                    raise ValueError('Forbidden file in the APK: ' + name)
        target = output / f'DrMario-HD-{args.android_version}-Android-arm64.apk'
        shutil.copyfile(args.android_apk, target)  # Preserve its original release signature.
        artifacts.append(target)
    records = [{'file':p.name, 'bytes':p.stat().st_size,
                'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in artifacts]
    (output / 'SHA256SUMS.txt').write_text(''.join(f'{r["sha256"]}  {r["file"]}\n' for r in records))
    (output / 'Portable-Build.json').write_text(json.dumps(records, indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', type=Path, required=True, help='Citra Nightly 2104 Emu folder')
    parser.add_argument('--textures', type=Path, required=True, help='Folder containing title-ID texture folders')
    parser.add_argument('--citra-source', type=Path, required=True, help='Corresponding unified Citra .tar.xz source')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--version', default='1.1.3')
    parser.add_argument('--android-apk', type=Path, help='Optional existing signed ROM-free release APK')
    parser.add_argument('--android-version', default='1.1.3')
    build(parser.parse_args())
