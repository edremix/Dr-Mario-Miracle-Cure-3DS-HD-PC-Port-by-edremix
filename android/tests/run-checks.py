"""JVM logic/security checks. Android API doubles are test-only, never packaged.

This does not test Android Binder, UI focus, a real launcher or cloud networking.
Run with Python 3 and --jdk pointing to Java 17.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
STUBS={
'android/content/ComponentName.java':'''package android.content; public class ComponentName { public ComponentName(Context c,Class<?> k){} }''',
'android/content/ContentValues.java':'''package android.content; public class ContentValues {}''',
'android/content/pm/ApplicationInfo.java':'''package android.content.pm; public class ApplicationInfo { public String dataDir; }''',
'android/content/pm/ProviderInfo.java':'''package android.content.pm; public class ProviderInfo { public android.os.Bundle metaData; }''',
'android/content/pm/Signature.java':'''package android.content.pm; public class Signature { public byte[] toByteArray(){return new byte[0];} }''',
'android/content/pm/PackageInfo.java':'''package android.content.pm; public class PackageInfo { public Signature[] signatures; }''',
'android/content/pm/PackageManager.java':'''package android.content.pm;
public class PackageManager {
 public static final int GET_META_DATA=1,GET_SIGNATURES=2,CERT_INPUT_SHA256=3;
 public ProviderInfo provider=new ProviderInfo(); public boolean certificateGood=true;
 public boolean hasSigningCertificate(String name,byte[] cert,int kind) {
  StringBuilder text=new StringBuilder();for(byte b:cert)text.append(String.format("%02x",b));
  return certificateGood && name.equals("com.recomplauncher.app") && kind==CERT_INPUT_SHA256 &&
   text.toString().equals("d8da33070e8d7a714ec7fc5af25bec00656410276c8b9b9d7d13e7996cace3c5");
 }
 public ProviderInfo getProviderInfo(android.content.ComponentName n,int f)throws NameNotFoundException{return provider;}
 public PackageInfo getPackageInfo(String n,int f)throws NameNotFoundException{return new PackageInfo();}
 public static class NameNotFoundException extends Exception {}
}''',
'android/content/Context.java':'''package android.content;
public class Context {
 public final java.io.File root; public final android.content.pm.PackageManager pm=new android.content.pm.PackageManager();
 public Context(java.io.File root){this.root=root;}
 public java.io.File getFilesDir(){return new java.io.File(root,"files");}
 public java.io.File getExternalFilesDir(String s){return new java.io.File(root,"external");}
 public android.content.pm.PackageManager getPackageManager(){return pm;}
 public android.content.pm.ApplicationInfo getApplicationInfo(){android.content.pm.ApplicationInfo a=new android.content.pm.ApplicationInfo();a.dataDir=root.toString();return a;}
}''',
'android/content/ContentProvider.java':'''package android.content;
public abstract class ContentProvider {
 public Context context;public String caller;
 public Context getContext(){return context;} public String getCallingPackage(){return caller;}
 public abstract boolean onCreate();
 public android.os.Bundle call(String method,String arg,android.os.Bundle extras){return null;}
 public abstract android.database.Cursor query(android.net.Uri u,String[] p,String s,String[] a,String o);
 public abstract String getType(android.net.Uri u);
 public abstract android.net.Uri insert(android.net.Uri u,ContentValues v);
 public abstract int delete(android.net.Uri u,String s,String[] a);
 public abstract int update(android.net.Uri u,ContentValues v,String s,String[] a);
 public android.os.ParcelFileDescriptor openFile(android.net.Uri u,String m)throws java.io.FileNotFoundException{return null;}
}''',
'android/database/Cursor.java':'''package android.database; public interface Cursor {}''',
'android/net/Uri.java':'''package android.net;
public final class Uri { private final String raw;private Uri(String s){raw=s;}public static Uri parse(String s){return new Uri(s);}
 public java.util.List<String> getPathSegments(){java.util.List<String> out=new java.util.ArrayList<>();for(String p:java.net.URI.create(raw).getPath().split("/"))if(!p.isEmpty())out.add(p);return out;}
}''',
'android/os/Build.java':'''package android.os; public final class Build {public static class VERSION {public static int SDK_INT=34;}}''',
'android/os/Bundle.java':'''package android.os;
public class Bundle {private final java.util.Map<String,Object> map=new java.util.HashMap<>();
 public void putInt(String k,int v){map.put(k,v);} public int getInt(String k){return (Integer)map.get(k);}
 public void putBoolean(String k,boolean v){map.put(k,v);}public boolean getBoolean(String k){return Boolean.TRUE.equals(map.get(k));}
 public void putString(String k,String v){map.put(k,v);}public String getString(String k){return (String)map.get(k);}
 public void putStringArray(String k,String[] v){map.put(k,v);}public String[] getStringArray(String k){return (String[])map.get(k);}
 public void putLongArray(String k,long[] v){map.put(k,v);}public long[] getLongArray(String k){return (long[])map.get(k);}
}''',
'android/os/ParcelFileDescriptor.java':'''package android.os;
public class ParcelFileDescriptor implements java.io.Closeable {
 public static final int MODE_READ_ONLY=1,MODE_WRITE_ONLY=2,MODE_CREATE=4,MODE_TRUNCATE=8;
 private java.io.RandomAccessFile file;
 public static ParcelFileDescriptor open(java.io.File f,int mode)throws java.io.FileNotFoundException {
  ParcelFileDescriptor p=new ParcelFileDescriptor();p.file=new java.io.RandomAccessFile(f,mode==1?"r":"rw");
  if((mode&8)!=0)try{p.file.setLength(0);}catch(java.io.IOException e){throw new java.io.FileNotFoundException();}return p;
 }
 public java.io.FileDescriptor getFileDescriptor()throws java.io.IOException{return file.getFD();}
 public void close()throws java.io.IOException{file.close();}
}'''
}
HARNESS=r'''
import android.content.*;import android.os.*;import android.net.Uri;
import com.recomplauncher.savedoor.RecompSaveDoor;
import java.io.*;import java.nio.file.*;import java.util.*;
public class SaveDoorTest {
 static int checks;
 interface Action {void run()throws Exception;}
 static void yes(boolean value){checks++;if(!value)throw new AssertionError("check "+checks);}
 static void denied(Action action)throws Exception {checks++;try{action.run();throw new AssertionError("Expected denial "+checks);}catch(SecurityException expected){}}
 static void missing(Action action)throws Exception {checks++;try{action.run();throw new AssertionError("Expected invalid path "+checks);}catch(FileNotFoundException expected){}}
 static Uri uri(String path){return Uri.parse("content://de.edremix.drmario.importer.recompsaves/"+path);}
 public static void main(String[] args)throws Exception {
  Context context=new Context(new File(args[0]));context.getFilesDir().mkdirs();
  context.pm.provider.metaData=new Bundle();context.pm.provider.metaData.putString("recomplauncher.saves","{files}/saves");
  RecompSaveDoor door=new RecompSaveDoor();door.context=context;door.caller="evil.app";yes(door.onCreate());
  denied(()->door.call("info",null,null));denied(()->door.call("list",null,null));
  denied(()->door.openFile(uri("0/slot.sav"),"r"));denied(()->door.query(uri("0/x"),null,null,null,null));
  denied(()->door.insert(uri("0/x"),new ContentValues()));denied(()->door.delete(uri("0/x"),null,null));
  denied(()->door.update(uri("0/x"),new ContentValues(),null,null));
  yes(door.getType(uri("0/x"))==null);
  door.caller="com.recomplauncher.app";context.pm.certificateGood=false;
  denied(()->door.call("info",null,null));denied(()->door.openFile(uri("0/x.rl-part"),"w"));
  context.pm.certificateGood=true;Bundle info=door.call("info",null,null);yes(info.getInt("version")==1);yes(info.getInt("places")==1);
  yes(door.call("list",null,null).getStringArray("files").length==0);
  missing(()->door.openFile(uri("0/slot.sav"),"w"));
  missing(()->door.openFile(uri("0/../private.rl-part"),"w"));
  missing(()->door.openFile(uri("0/%2e%2e/private.rl-part"),"w"));
  missing(()->door.openFile(uri("1/slot.rl-part"),"w"));
  missing(()->door.openFile(uri("-1/slot.rl-part"),"w"));
  try(ParcelFileDescriptor file=door.openFile(uri("0/slot.sav.rl-part"),"w")){
   new FileOutputStream(file.getFileDescriptor()).write(new byte[]{1,2,3,4});
  }
  yes(door.call("list",null,null).getStringArray("files").length==0);
  Bundle move=new Bundle();move.putString("to","0/slot.sav");yes(door.call("move","0/slot.sav.rl-part",move).getBoolean("ok"));
  Bundle list=door.call("list",null,null);yes(Arrays.equals(list.getStringArray("files"),new String[]{"0/slot.sav"}));
  yes(list.getLongArray("sizes")[0]==4);yes(list.getLongArray("times")[0]>0);
  try(ParcelFileDescriptor file=door.openFile(uri("0/slot.sav"),"r")){yes(new FileInputStream(file.getFileDescriptor()).read()==1);}
  yes(!door.call("move","0/slot.sav",move).getBoolean("ok"));
  yes(!door.call("delete","0/../slot.sav",null).getBoolean("ok"));
  yes(!door.call("delete","999/slot.sav",null).getBoolean("ok"));
  yes(!door.call("delete","0/x\\evil",null).getBoolean("ok"));
  yes(!door.call("delete","0/./slot.sav",null).getBoolean("ok"));
  yes(door.call("delete","0/slot.sav",null).getBoolean("ok"));
  yes(!door.call("delete","0/slot.sav",null).getBoolean("ok"));
  // Settings, ROMs and textures live outside the declared root and are never listed.
  Files.write(context.getFilesDir().toPath().resolve("private.txt"),new byte[]{9});
  yes(door.call("list",null,null).getStringArray("files").length==0);
  yes(!door.call("move","0/no.rl-part",move).getBoolean("ok"));
  yes(door.call("unsupported",null,null)==null);
  // Bad metadata cannot expand a root with parent components.
  context.pm.provider.metaData.putString("recomplauncher.saves","{files}/../secrets");
  yes(door.call("info",null,null).getInt("places")==0);
  context.pm.provider.metaData.putString("recomplauncher.saves","{files}/saves");
  door.caller=null;denied(()->door.call("info",null,null));
  System.out.println("Save door: "+checks+" authorization/path/backup/restore checks passed (Android API doubles)");
 }
}
'''

def main(args):
    provider_source=(ROOT/'app/src/main/java/com/recomplauncher/savedoor/RecompSaveDoor.java').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(provider_source)).encode()+b'\0'+provider_source).hexdigest()=='c71fbfd56d7266f860ca4e1fd6105179a85aa194', 'The upstream save door was changed'
    ns='{http://schemas.android.com/apk/res/android}'
    manifest=ET.parse(ROOT/'app/src/main/AndroidManifest.xml').getroot()
    provider=next(p for p in manifest.findall('application/provider') if p.get(ns+'name')=='com.recomplauncher.savedoor.RecompSaveDoor')
    assert provider.get(ns+'authorities')=='${applicationId}.recompsaves'
    spec=provider.find('meta-data').get(ns+'value')
    assert spec=='{files}/citra-user/sdmc/Nintendo 3DS/'+'0'*32+'/'+'0'*32+'/title/00040000/0013bb00/data'
    assert manifest.find('queries/package').get(ns+'name')=='com.recomplauncher.app'
    with tempfile.TemporaryDirectory(prefix='drmario-checks-') as temporary:
        build=Path(temporary)
        for name,content in STUBS.items():
            path=build/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content)
        (build/'SaveDoorTest.java').write_text(HARNESS)
        sources=[*build.rglob('*.java'),ROOT/'tests/GamepadDefaultsTest.java',ROOT/'tests/MenuInputTest.java',
                 ROOT/'app/src/main/java/com/recomplauncher/savedoor/RecompSaveDoor.java',
                 ROOT/'app/src/main/java/org/citra/citra_emu/standalone/GamepadDefaults.java',
                 ROOT/'app/src/main/java/org/citra/citra_emu/standalone/MenuInput.java']
        javac=args.jdk/'bin/javac.exe';java=args.jdk/'bin/java.exe'
        subprocess.run([str(javac),'-d',str(build),*map(str,sources)],check=True)
        for test in ['SaveDoorTest','MenuInputTest','GamepadDefaultsTest']:
            subprocess.run([str(java),'-cp',str(build),test,str(build/'app')],check=True)
    print('Manifest: save-only root, authority and launcher visibility checked')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--jdk',type=Path,required=True)
    main(parser.parse_args())
