"""Isolated Windows installer checks using non-runnable ROM header fixtures.

No desktop/registry registration and no game launch. Leave preserved settings
and generated test data under --workspace for inspection.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import subprocess
import zipfile


def sha(data): return hashlib.sha256(data).hexdigest()


def run(exe, arguments, expected=0):
    result = subprocess.run([str(exe), *arguments], timeout=180)
    assert result.returncode == expected, (exe.name, result.returncode, expected)


def open_payload(path):
    data = path.read_bytes()
    assert data[-48:-40] == b'DRM11ZIP'
    size = struct.unpack_from('<q', data, len(data)-40)[0]
    packed = data[-48-size:-48]
    assert hashlib.sha256(packed).digest() == data[-32:]
    archive = zipfile.ZipFile(io.BytesIO(packed))
    assert archive.testzip() is None
    return archive


def main(args):
    root = args.workspace.resolve()
    assert not root.exists(), 'Choose a new test workspace.'
    root.mkdir(parents=True)
    exe = args.installer.resolve()
    fixture = root / 'header-only.cxi'
    data = bytearray(512)
    data[256:260] = b'NCCH'
    struct.pack_into('<Q', data, 280, 0x000400000013BB00)
    fixture.write_bytes(data)
    digest = sha(data)
    denied = {'.3ds', '.cci', '.cxi', '.cia', '.nds', '.iso', '.p12', '.jks', '.keystore', '.keys'}
    with open_payload(exe) as archive, open_payload(args.base_installer.resolve()) as old:
        names = archive.namelist()
        assert not any(n.startswith('Game/') or Path(n).suffix.lower() in denied for n in names)
        assert 'portable.txt' not in names and 'recomplauncher.json' not in names
        textures = [n for n in names if n.startswith('Emu/user/load/textures/') and n.endswith('.png')]
        assert len(textures) == 428
        for n in names:
            data = archive.read(n)
            assert data[256:260] not in (b'NCCH', b'NCSD'), n
            if n.startswith('Emu/'):
                assert data == old.read(n), n
        (root / 'Uninstall-version-check.exe').write_bytes(archive.read('Uninstall.exe'))
        (root / 'Launcher-version-check.exe').write_bytes(archive.read('DrMario.exe'))
        # A separate source download must be ROM-free and match the actual sources.
        with zipfile.ZipFile(args.sources) as sources:
            assert sources.testzip() is None
            for n in sources.namelist():
                assert Path(n).suffix.lower() not in denied
                if n.startswith('Sources/'):
                    assert sources.read(n) == archive.read(n), n
    for label, initial in [('fresh', exe), ('upgrade-from-1.1', args.base_installer.resolve())]:
        destination = root / (label + ' ü install')
        arguments = ['/S', '/TEST=1', '/D=' + str(destination), '/ROM=' + str(fixture), '/LOG=' + str(root / (label+'.log'))]
        run(initial, arguments)
        assert sha((destination / 'Game/DrMario.3ds').read_bytes()) == digest
        config = destination / 'Emu/user/config/qt-config.ini'
        with config.open('a', encoding='utf-8') as stream:
            stream.write('\n[InstallerVerification]\nkeep_setting=true\n')
        custom = destination / 'Emu/user/config/custom/000400000013BB00.ini'
        before = custom.read_bytes()
        save = destination / 'Emu/user/sdmc/installer-test-save.dat'
        save.parent.mkdir(exist_ok=True)
        save.write_bytes(b'preserve generated test save')
        run(exe, arguments)
        assert 'keep_setting=true' in config.read_text(encoding='utf-8')
        assert custom.read_bytes() == before and save.read_bytes() == b'preserve generated test save'
        assert sha((destination / 'Game/DrMario.3ds').read_bytes()) == digest
        run(destination / 'DrMario.exe', ['--validate'])
        # The real bootstrap copies itself outside the install folder before removal.
        # Use the extracted identical helper here so Windows does not lock its own file.
        run(root / 'Uninstall-version-check.exe', ['/S', '/UNINSTALLFROM=' + str(destination)])
        assert not (destination / 'DrMario.exe').exists() and not (destination / 'Game/DrMario.3ds').exists()
        assert config.exists() and custom.read_bytes() == before and save.exists()
        print('PASS:', label, 'install/update, ROM copy, config/save preservation, launcher validation, uninstall', flush=True)
    wrong = root / 'wrong-title.cxi'
    data = bytearray(512)
    data[256:260] = b'NCCH'
    struct.pack_into('<Q', data, 280, 123)
    wrong.write_bytes(data)
    for label, rom in [('missing', ''), ('wrong-title', str(wrong))]:
        destination = root / ('rejected-' + label)
        run(exe, ['/S', '/TEST=1', '/D=' + str(destination), '/ROM=' + rom], 2)
        assert not destination.exists()
    corrupt = root / 'corrupt-setup.exe'
    data = bytearray(exe.read_bytes())
    data[-1000] ^= 1
    corrupt.write_bytes(data)
    destination = root / 'rejected-corruption'
    run(corrupt, ['/S', '/TEST=1', '/D=' + str(destination), '/ROM=' + str(fixture)], 2)
    assert not destination.exists() and sha(fixture.read_bytes()) == digest
    report = {'version': '1.1.3', 'rom_free': True, 'textures': 428,
              'runtime_and_hd_equal_to_1_1': True, 'fresh_install': True,
              'upgrade_from_1_1': True, 'config_and_save_preservation': True,
              'rom_import_header_fixture': True, 'uninstall_preserves_data': True,
              'missing_and_wrong_rom_rejected': True, 'corruption_rejected': True,
              'system_registration': 'skipped by /TEST=1', 'gameplay_tested': False}
    (root / 'Verification.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--installer', type=Path, required=True)
    parser.add_argument('--base-installer', type=Path, required=True)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--workspace', type=Path, required=True)
    main(parser.parse_args())
