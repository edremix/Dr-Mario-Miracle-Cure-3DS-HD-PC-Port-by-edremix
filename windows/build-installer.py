"""Build only the ROM-free Windows 1.1.3 installer from pinned public inputs."""
import argparse
import hashlib
import html
import io
import json
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = '6a0df8fdefb6fd7d87f0b279df4b0ee1d4b7c900b91eac1f98e115772bcd4718'
VERSION = '1.1.3'
AUDIT = runpy.run_path(str(ROOT / 'windows/build-portable.py'))


def compile_setup(target, manifest, uninstaller=False):
    compiler = Path('C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe')
    command = [str(compiler), '/nologo', '/target:winexe', '/platform:x64', '/optimize+',
               '/out:' + str(target), '/win32icon:' + str(ROOT / 'windows/DrMario.ico'),
               '/win32manifest:' + str(manifest),
               '/define:' + ('UNINSTALLER' if uninstaller else 'IMPORT')]
    command += ['/r:' + name + '.dll' for name in ('System.Windows.Forms', 'System.Drawing',
                'System.IO.Compression', 'System.IO.Compression.FileSystem', 'Microsoft.CSharp')]
    command.append(str(ROOT / 'windows/Setup.cs'))
    subprocess.run(command, check=True)


def main(args):
    base = args.base_installer.read_bytes()
    if hashlib.sha256(base).hexdigest() != BASE_SHA:
        raise ValueError('Supply the original public ROM-free Windows 1.1 installer.')
    assert base[-48:-40] == b'DRM11ZIP'
    length = struct.unpack_from('<q', base, len(base) - 40)[0]
    payload = base[-48-length:-48]
    assert hashlib.sha256(payload).digest() == base[-32:]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='drmario-installer-') as temporary:
        build = Path(temporary)
        stage = build / 'files'
        stage.mkdir()
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            assert archive.testzip() is None
            for entry in archive.infolist():
                relative = Path(entry.filename)
                assert not relative.is_absolute() and '..' not in relative.parts
                assert ':' not in entry.filename and '\\' not in entry.filename
                if entry.is_dir() or relative.parts[0] in {'Sources', 'Documentation'}:
                    continue
                target = stage / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(entry))
                AUDIT['audit_file'](target)
            natives = [n for n in archive.namelist() if n.startswith('Sources/') and n.endswith('.tar.xz')]
            assert len(natives) == 1
            native = archive.read(natives[0])
        assert not (stage / 'Game').exists() and not (stage / 'portable.txt').exists()
        assert len(list((stage / 'Emu/user/load/textures').rglob('*.png'))) == 428
        AUDIT['compile_launcher'](stage / 'DrMario.exe')
        manifest = build / 'setup.manifest'
        manifest.write_text('<?xml version="1.0" encoding="utf-8"?><assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"><trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo><compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application><supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/></application></compatibility></assembly>')
        compile_setup(stage / 'Uninstall.exe', manifest, True)
        stub = build / 'setup.exe'
        compile_setup(stub, manifest)
        sources = stage / 'Sources'
        sources.mkdir()
        for name in ('Setup.cs', 'launcher.c', 'launcher.rc', 'portable.h', 'DrMario.ico',
                     'portable-defaults.ini', 'build-portable.py', 'build-installer.py', 'test-portable.py', 'test-installer.py'):
            shutil.copyfile(ROOT / 'windows' / name, sources / name)
        (sources / Path(natives[0]).name).write_bytes(native)
        shutil.copyfile(manifest, sources / 'setup.manifest')
        guide = (ROOT / 'docs/WINDOWS-INSTALLER.md').read_text(encoding='utf-8')
        (sources / 'BUILD-SETUP.txt').write_text('Windows installer 1.1.3 corresponding sources. See Documentation/Installation-and-Setup.md for build requirements and the pinned base download. Restore these Sources files under windows/ and the guide under docs/WINDOWS-INSTALLER.md. Run windows/build-installer.py. The installer is a compiled .NET Framework x64 executable followed by a ZIP and a footer: ASCII DRM11ZIP, little-endian signed Int64 ZIP length, 32-byte SHA-256 of that ZIP. IMPORT is the only distributed setup flavor; UNINSTALLER builds the small uninstaller. /S /TEST=1 /D=<folder> /ROM=<file> supports isolated checks without registry or shortcut registration. Citra corresponding source and dependencies are in the included tar.xz. No ROM or private signing inputs are supplied.\n')
        docs = stage / 'Documentation'
        docs.mkdir()
        (docs / 'Installation-and-Setup.md').write_text(guide, encoding='utf-8')
        (docs / 'Installation-and-Setup.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Dr. Mario HD 1.1.3 — Installation and Setup</title><style>body{font:16px/1.6 system-ui;max-width:980px;margin:40px auto;padding:24px;color:#183c42}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}</style><pre>' + html.escape(guide) + '</pre></html>', encoding='utf-8')
        for p in stage.rglob('*'):
            if p.is_file(): AUDIT['audit_file'](p)
        archive_path = build / 'payload.zip'
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for p in sorted(stage.rglob('*')):
                if p.is_file(): archive.write(p, p.relative_to(stage).as_posix())
        packed = archive_path.read_bytes()
        installer = output / f'DrMario-HD-PC-Port-{VERSION}-Setup-Without-ROM.exe'
        installer.write_bytes(stub.read_bytes() + packed + b'DRM11ZIP' + struct.pack('<q', len(packed)) + hashlib.sha256(packed).digest())
        source_zip = output / f'DrMario-HD-PC-Port-{VERSION}-Windows-Installer-source.zip'
        with zipfile.ZipFile(source_zip, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for p in sorted(sources.iterdir()):
                archive.write(p, 'Sources/' + p.name)
            archive.write(docs / 'Installation-and-Setup.md', 'Documentation/Installation-and-Setup.md')
            archive.write(stage / 'LICENSE-Citra.txt', 'LICENSE-Citra.txt')
        for p in (installer, source_zip):
            print(json.dumps({'file': p.name, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}), flush=True)
        shutil.copyfile(docs / 'Installation-and-Setup.md', output / 'Windows-Installer-Installation-and-Setup-EN.md')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-installer', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args())
