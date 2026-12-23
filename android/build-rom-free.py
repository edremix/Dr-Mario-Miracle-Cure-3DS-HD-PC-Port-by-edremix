"""Build only the signed ROM-free Android edition using the published 1.0.1 runtime.

Set DRMARIO_KEYSTORE and DRMARIO_KEYPASS locally. Never commit signing material.
Requires Java 17, Android SDK 34 and the Gradle wrapper dependencies (cached or online).
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parent
BASE_SHA256='d1a2dda2882fca930f30eb19cac513658690e129b49fb44e1be69c24f32127f7'
FORBIDDEN={'.3ds','.cci','.cxi','.cia','.nds','.iso','.keys','.p12','.jks','.keystore'}

def sha(data): return hashlib.sha256(data).hexdigest()

def build(args):
    if not os.environ.get('DRMARIO_KEYSTORE') or not os.environ.get('DRMARIO_KEYPASS'):
        raise RuntimeError('Set DRMARIO_KEYSTORE and DRMARIO_KEYPASS before building.')
    if sha(args.base_apk.read_bytes())!=BASE_SHA256:
        raise ValueError('Use the published, ROM-free Android 1.0.1 APK as the runtime input.')
    with zipfile.ZipFile(args.base_apk) as base:
        assert base.testzip() is None
        for name in base.namelist():
            if Path(name).suffix.lower() in FORBIDDEN:
                raise ValueError('Forbidden file in the runtime input: '+name)
            if name.startswith('lib/arm64-v8a/') and name.endswith('.so'):
                target=ROOT/'app/src/main/jniLibs/arm64-v8a'/Path(name).name
            elif name in ['assets/standalone/hd.zip','assets/standalone/hd-hashes.json']:
                target=ROOT/'app/src/main'/name
            else: continue
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(base.read(name))
    # Refuse a stale ROM left by a different flavor in either source set.
    for folder in [ROOT/'app/src/main/assets',ROOT/'app/src/importRom']:
        if folder.exists():
            for path in folder.rglob('*'):
                if path.is_file() and path.suffix.lower() in FORBIDDEN:
                    raise ValueError('Remove game/private material from the ROM-free source set: '+str(path))
    env=dict(os.environ,JAVA_HOME=str(args.jdk.resolve()),ANDROID_HOME=str(args.sdk.resolve()),
             ANDROID_SDK_ROOT=str(args.sdk.resolve()),ANDROID_USER_HOME=str(args.sdk.resolve().parent/'android-user'),
             GRADLE_USER_HOME=str(args.gradle_cache.resolve()))
    env['PATH']=str(args.jdk.resolve()/'bin')+os.pathsep+env.get('PATH','')
    command=[str(args.jdk.resolve()/'bin/java.exe'),'-classpath',str(ROOT/'gradle/wrapper/gradle-wrapper.jar'),
             'org.gradle.wrapper.GradleWrapperMain',':app:assembleImportRomRelease','--console=plain','--no-daemon','--stacktrace']
    if args.offline: command.append('--offline')
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/'build.log').open('w',encoding='utf-8') as log:
        result=subprocess.run(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError('Build failed; see build.log (exit '+str(result.returncode)+').')
    source=ROOT/'app/build/outputs/apk/importRom/release/app-importRom-release.apk'
    target=args.output/'DrMario-HD-1.1.3-Android-arm64.apk'
    shutil.copyfile(source,target)
    signer=[str(args.jdk.resolve()/'bin/java.exe'),'-jar',str(args.sdk.resolve()/'build-tools/34.0.0/lib/apksigner.jar')]
    certificates=[]
    for apk in [args.base_apk,target]:
        verification=subprocess.check_output([*signer,'verify','--print-certs',str(apk.resolve())],text=True)
        certificates.append(next(line.split(': ',1)[1] for line in verification.splitlines() if 'certificate SHA-256 digest:' in line))
    assert certificates[0]==certificates[1],'The update signing certificate changed.'
    with zipfile.ZipFile(args.base_apk) as base, zipfile.ZipFile(target) as apk:
        assert apk.testzip() is None
        libraries={n for n in apk.namelist() if n.startswith('lib/') and n.endswith('.so')}
        assert libraries=={n for n in base.namelist() if n.startswith('lib/') and n.endswith('.so')}
        assert len(libraries)==7
        dex=b''.join(apk.read(n) for n in apk.namelist() if n.startswith('classes') and n.endswith('.dex'))
        assert b'RecompSaveDoor' in dex and b'MenuInput' in dex and b'GamepadDefaults' in dex
        for name in apk.namelist():
            assert Path(name).suffix.lower() not in FORBIDDEN,name
            if name.startswith('lib/') or name.startswith('assets/standalone/'):
                assert sha(apk.read(name))==sha(base.read(name)),name
        hashes=json.loads(apk.read('assets/standalone/hd-hashes.json'))
        with zipfile.ZipFile(io.BytesIO(apk.read('assets/standalone/hd.zip'))) as textures:
            assert textures.testzip() is None
            assert sum(n.endswith('.png') for n in textures.namelist())==428
            for name in textures.namelist():
                assert Path(name).suffix.lower() not in FORBIDDEN
                assert sha(textures.read(name))==hashes[name]
    badging=subprocess.check_output([str(args.sdk.resolve()/'build-tools/34.0.0/aapt2.exe'),'dump','badging',str(target.resolve())],text=True)
    assert "package: name='de.edremix.drmario.importer'" in badging
    assert "versionCode='413'" in badging and "versionName='1.1.3'" in badging
    assert "native-code: 'arm64-v8a'" in badging
    assert 'leanback-launchable-activity' in badging
    record={'file':target.name,'bytes':target.stat().st_size,'sha256':sha(target.read_bytes()),
            'version':'1.1.3','version_code':413,'same_signer_as_1_0_1':True,'certificate_sha256':certificates[1],
            'rom_included':False,'native_libraries_unchanged':True,'hd_textures_unchanged':428,
            'device_test':'Not performed'}
    (args.output/'Android-Build.json').write_text(json.dumps(record,indent=2)+'\n')
    (args.output/'SHA256SUMS.txt').write_text(record['sha256']+'  '+target.name+'\n')
    print(json.dumps(record,indent=2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-apk',type=Path,required=True)
    parser.add_argument('--sdk',type=Path,required=True)
    parser.add_argument('--jdk',type=Path,required=True)
    parser.add_argument('--gradle-cache',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--offline',action='store_true')
    build(parser.parse_args())
