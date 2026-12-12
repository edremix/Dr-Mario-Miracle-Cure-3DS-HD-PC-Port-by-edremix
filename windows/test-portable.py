"""Windows integration checks against the compiled adapter (no copyrighted ROM).

Run: python windows/test-portable.py --launcher path/to/DrMario.exe
The tiny fake NCCH headers are test fixtures, not runnable game dumps.
"""
import argparse
import configparser
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import time
import unittest
import runpy

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--launcher', type=Path, required=True)
OPTIONS, REST = parser.parse_known_args()
LAUNCHER = OPTIONS.launcher.resolve()


class PortableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub_temp = tempfile.TemporaryDirectory(prefix='drmario-runtime-test-')
        cls.stub_root = Path(cls.stub_temp.name)
        source = cls.stub_root / 'windows'
        source.mkdir()
        for name in ('launcher.rc', 'DrMario.ico', 'portable.h'):
            shutil.copyfile(ROOT / 'windows' / name, source / name)
        (source / 'launcher.c').write_text(r'''
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <stdio.h>
#include <wchar.h>
int WINAPI wWinMain(HINSTANCE a,HINSTANCE b,PWSTR c,int d) {
    (void)a;(void)b;(void)c;(void)d;
    wchar_t path[32768],value[32]={0};
    GetModuleFileNameW(NULL,path,32768);*wcsrchr(path,L'\\')=0;
    wcscat_s(path,32768,L"\\user\\captured-command.txt");
    FILE *file=NULL;_wfopen_s(&file,path,L"w, ccs=UTF-8");
    if(file){fwprintf(file,L"%s",GetCommandLineW());fclose(file);}
    GetEnvironmentVariableW(L"DRMARIO_TEST_WAIT",value,32);
    if(value[0])Sleep((DWORD)_wtoi(value));
    GetEnvironmentVariableW(L"DRMARIO_TEST_EXIT",value,32);
    return value[0] ? _wtoi(value) : 0;
}
''')
        compiler = runpy.run_path(str(ROOT / 'windows/build-portable.py'))['compile_launcher']
        compiler.__globals__['ROOT'] = cls.stub_root
        cls.stub = cls.stub_root / 'fake-runtime.exe'
        compiler(cls.stub)

    @classmethod
    def tearDownClass(cls):
        cls.stub_temp.cleanup()

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='drmario-test-')
        self.install = Path(self.temporary.name) / 'HD game'
        self.install.mkdir()
        (self.install / 'Emu').mkdir()
        (self.install / 'Defaults').mkdir()
        shutil.copyfile(LAUNCHER, self.install / 'DrMario.exe')
        shutil.copyfile(ROOT / 'windows/portable-defaults.ini', self.install / 'Defaults/qt-config.ini')
        shutil.copyfile(self.stub, self.install / 'Emu/citra-qt.exe')
        (self.install / 'portable.txt').touch()
        self.data = self.install / 'Emu/user'
        self.rom = Path(self.temporary.name) / 'my own copy.cxi'
        header = bytearray(512)
        header[256:260] = b'NCCH'
        struct.pack_into('<Q', header, 280, 0x000400000013BB00)
        self.rom.write_bytes(header)
        self.env = {k:v for k,v in os.environ.items() if not k.startswith('RECOMPLAUNCHER')}

    def tearDown(self):
        # Windows scanners may briefly retain an executable after its process exits.
        for attempt in range(20):
            try:
                self.temporary.cleanup()
                return
            except PermissionError:
                if attempt==19:
                    raise
                time.sleep(0.3)

    def run_adapter(self, *args):
        return subprocess.run([str(self.install / 'DrMario.exe'), '--validate',
                               '--game=' + str(self.rom), *args],
                              env=self.env, timeout=15).returncode

    def config(self):
        config = configparser.ConfigParser(interpolation=None)
        config.read(self.data / 'config/qt-config.ini')
        return config

    def test_portable_data_and_updater_settings(self):
        self.assertEqual(self.run_adapter(), 0)
        self.assertTrue((self.data / 'config/qt-config.ini').is_file())
        self.assertEqual(self.config()['UI'][r'Updater\check_for_update_on_start'], 'false')
        self.assertEqual(self.config()['Data%20Storage']['use_custom_storage'], 'false')

    def test_settings_and_saves_survive_repeated_starts(self):
        self.assertEqual(self.run_adapter(), 0)
        path = self.data / 'config/qt-config.ini'
        path.write_text(path.read_text().replace('resolution_factor=10', 'resolution_factor=3') + '\n[Custom]\nkeep=yes\n')
        save = self.data / 'sdmc/example.sav'
        save.parent.mkdir()
        save.write_bytes(b'preserve this save')
        self.assertEqual(self.run_adapter(), 0)
        self.assertEqual(self.config()['Renderer']['resolution_factor'], '3')
        self.assertEqual(self.config()['Custom']['keep'], 'yes')
        self.assertEqual(save.read_bytes(), b'preserve this save')

    def test_rejects_wrong_game(self):
        header = bytearray(self.rom.read_bytes())
        struct.pack_into('<Q', header, 280, 0x0004000000030100)
        self.rom.write_bytes(header)
        self.assertEqual(self.run_adapter(), 3)

    def test_rejects_truncated_partition(self):
        header = bytearray(512)
        header[256:260] = b'NCSD'
        struct.pack_into('<I', header, 288, 0xFFFFFFFE)
        self.rom.write_bytes(header)
        self.assertEqual(self.run_adapter(), 3)

    def test_accepts_ncsd_partition(self):
        header = bytearray(512)
        header[256:260] = b'NCSD'
        struct.pack_into('<I', header, 288, 1)
        self.rom.write_bytes(header + self.rom.read_bytes())
        self.assertEqual(self.run_adapter(), 0)

    def test_missing_copy_has_specific_exit(self):
        self.rom.unlink()
        self.assertEqual(self.run_adapter(), 2)

    def test_preserves_existing_real_user_data(self):
        existing = self.install / 'Emu/user'
        existing.mkdir()
        (existing / 'player.sav').write_bytes(b'keep')
        self.assertEqual(self.run_adapter(), 0)
        self.assertEqual((existing / 'player.sav').read_bytes(), b'keep')

    def test_recovers_empty_directory_after_interrupted_initialization(self):
        (self.install / 'Emu/user').mkdir()
        self.assertEqual(self.run_adapter(), 0)

    def test_refuses_maintenance_tool(self):
        (self.install / 'maintenancetool.exe').touch()
        self.assertEqual(self.run_adapter(), 5)

    def test_environment_enables_portable_mode(self):
        (self.install / 'portable.txt').unlink()
        self.env['RECOMPLAUNCHER'] = '1'
        self.assertEqual(self.run_adapter(), 0)
        self.assertTrue((self.data / 'config/qt-config.ini').is_file())

    def test_old_installed_validate_still_works(self):
        (self.install / 'portable.txt').unlink()
        (self.install / 'Game').mkdir()
        shutil.copyfile(self.rom, self.install / 'Game/DrMario.3ds')
        result = subprocess.run([str(self.install / 'DrMario.exe'), '--validate'], env=self.env, timeout=15)
        self.assertEqual(result.returncode, 0)
        self.assertFalse(self.data.exists())

    def test_big_picture_and_explicit_window_mode(self):
        self.env['RECOMPLAUNCHER_MODE'] = 'bigpicture'
        for extra, expected in (([], ' -f -g '), (['--windowed'], ' -w -g ')):
            result = subprocess.run([str(self.install / 'DrMario.exe'),
                                     '--game=' + str(self.rom), *extra], env=self.env, timeout=30)
            self.assertEqual(result.returncode, 0)
            command = (self.data / 'captured-command.txt').read_text(encoding='utf-8-sig')
            self.assertIn(expected, command)
            self.assertIn(str(self.rom), command)

    def test_waits_for_child_and_returns_its_exit_code(self):
        self.env['DRMARIO_TEST_EXIT'] = '53'
        result = subprocess.run([str(self.install / 'DrMario.exe'), '--game', str(self.rom)],
                                env=self.env, timeout=30)
        self.assertEqual(result.returncode, 53)

    def test_no_arguments_still_start_installed_game(self):
        (self.install / 'portable.txt').unlink()
        (self.install / 'Game').mkdir()
        (self.data / 'config').mkdir(parents=True)
        shutil.copyfile(self.rom, self.install / 'Game/DrMario.3ds')
        result = subprocess.run([str(self.install / 'DrMario.exe')], env=self.env, timeout=30)
        self.assertEqual(result.returncode, 0)
        command = (self.data / 'captured-command.txt').read_text(encoding='utf-8-sig')
        self.assertIn(str(self.install / 'Game/DrMario.3ds'), command)
        self.assertNotIn(' -g ', command)  # Original installed startup command.

    def test_second_session_cannot_change_active_configuration(self):
        self.env['DRMARIO_TEST_WAIT'] = '4000'
        process = subprocess.Popen([str(self.install / 'DrMario.exe'), '--game', str(self.rom)], env=self.env)
        try:
            deadline = time.monotonic() + 25
            while not (self.data / 'captured-command.txt').exists():
                self.assertIsNone(process.poll())
                self.assertLess(time.monotonic(), deadline)
                time.sleep(0.1)
            self.assertEqual(self.run_adapter(), 4)
        finally:
            process.wait(timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[__file__, *REST], verbosity=2)
