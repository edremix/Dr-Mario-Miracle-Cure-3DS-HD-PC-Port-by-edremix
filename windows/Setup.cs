using System;
using System.IO;
using System.IO.Compression;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly:System.Reflection.AssemblyTitle("Dr. Mario Miracle Cure 3DS HD PC-Port by edremix")]
[assembly:System.Reflection.AssemblyProduct("Dr. Mario Miracle Cure 3DS HD PC-Port by edremix")]
[assembly:System.Reflection.AssemblyCompany("edremix")]
[assembly:System.Reflection.AssemblyVersion("1.1.2.0")]
[assembly:System.Reflection.AssemblyFileVersion("1.1.2.0")]

internal static class Program {
    internal const string Title="Dr. Mario Miracle Cure 3DS HD PC-Port by edremix";
    internal const string Version="1.1.2";
    internal const string ProductId="edremix-drmario-hd-windows-1";
    internal const string RegPath=@"Software\edremix\DrMarioHD";
    internal const string UninstallKey=@"Software\Microsoft\Windows\CurrentVersion\Uninstall\DrMarioHD";
#if BUNDLED
    internal const bool Bundled=true;
#else
    internal const bool Bundled=false;
#endif
#if UNINSTALLER
    internal const bool IsUninstaller=true;
#else
    internal const bool IsUninstaller=false;
#endif
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]
    static extern bool WritePrivateProfileString(string section,string key,string value,string path);
    internal static string Option(string[] args,string key) {
        string prefix="/"+key+"=";
        return args.FirstOrDefault(s=>s.StartsWith(prefix,StringComparison.OrdinalIgnoreCase)) == null ? "" :
            args.First(s=>s.StartsWith(prefix,StringComparison.OrdinalIgnoreCase)).Substring(prefix.Length);
    }
    static bool Flag(string[] args,string flag) {return args.Any(s=>s.Equals("/"+flag,StringComparison.OrdinalIgnoreCase));}
    [STAThread] static int Main(string[] args) {
        bool silent=Flag(args,"S");
        try {
            if(!Environment.Is64BitProcess)throw new Exception("This release requires 64-bit Windows.");
            if(IsUninstaller) return RunUninstaller(args,silent);
            string destination=Option(args,"D");
            if(destination.Length==0)destination=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","DrMarioHD");
            bool test=Option(args,"TEST")=="1";
            string rom=Option(args,"ROM");
            if(silent) {Install(destination,rom,test,null);return 0;}
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupForm(destination,rom));return 0;
        } catch(Exception e) {
            string log=Option(args,"LOG");if(log.Length>0)File.WriteAllText(log,e.ToString());
            if(!silent)MessageBox.Show(e.Message,Title,MessageBoxButtons.OK,MessageBoxIcon.Error);
            return e is InvalidDataException ? 2 : 1;
        }
    }
    internal static string CanonicalRoot(string root) {
        root=Path.GetFullPath(root).TrimEnd(Path.DirectorySeparatorChar);
        if(root.Length<5 || root.Equals(Path.GetPathRoot(root).TrimEnd('\\'),StringComparison.OrdinalIgnoreCase))
            throw new Exception("Choose an application folder, not the root of a drive.");
        return root;
    }
    internal static string SafePath(string root,string relative) {
        if(String.IsNullOrEmpty(relative)||Path.IsPathRooted(relative)||relative.IndexOf(':')>=0)
            throw new InvalidDataException("Invalid package path.");
        string result=Path.GetFullPath(Path.Combine(root,relative.Replace('/',Path.DirectorySeparatorChar)));
        if(!result.StartsWith(root.TrimEnd('\\')+"\\",StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException("A package path is outside the installation folder.");
        return result;
    }
    internal static void ValidateRom(string path) {
        try {
            using(var f=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.Read))using(var reader=new BinaryReader(f)) {
                if(f.Length<512 || f.Length>1073741824L)throw new InvalidDataException("Invalid ROM size.");
                f.Position=256;string magic=Encoding.ASCII.GetString(reader.ReadBytes(4));long start=0;
                if(magic=="NCSD") {f.Position=288;start=(long)reader.ReadUInt32()*512L;}
                else if(magic!="NCCH")throw new InvalidDataException("Unsupported ROM container.");
                if(start+288>f.Length)throw new InvalidDataException("Truncated ROM partition.");
                f.Position=start+256;
                if(Encoding.ASCII.GetString(reader.ReadBytes(4))!="NCCH")throw new InvalidDataException("Invalid ROM partition.");
                f.Position=start+280;
                if(reader.ReadUInt64()!=0x000400000013BB00UL)throw new InvalidDataException("The title ID does not match Dr. Mario: Miracle Cure.");
            }
        } catch(Exception e) {
            throw new InvalidDataException("Select a compatible Dr. Mario: Miracle Cure ROM (.3ds, .cci or .cxi; title ID 000400000013BB00). "+e.Message,e);
        }
    }
    static void CheckNotRunning(string root) {
        foreach(var p in Process.GetProcessesByName("citra-qt")) {
            string path=null;try {path=p.MainModule.FileName;}catch{}finally{p.Dispose();}
            if(path!=null && path.StartsWith(root+"\\",StringComparison.OrdinalIgnoreCase))
                throw new Exception("Close the game and its Citra window before continuing.");
        }
    }
    static string ExtractPayload(Action<int,string> progress) {
        string temp=Path.Combine(Path.GetTempPath(),"DrMarioSetup-"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(temp);
        try {
            string zip=Path.Combine(temp,"payload.zip"),stage=Path.Combine(temp,"files");Directory.CreateDirectory(stage);
            using(var source=File.OpenRead(Application.ExecutablePath))using(var br=new BinaryReader(source)) {
                if(source.Length<48)throw new InvalidDataException("The installer payload is missing.");
                source.Position=source.Length-48;
                if(Encoding.ASCII.GetString(br.ReadBytes(8))!="DRM11ZIP")throw new InvalidDataException("The installer payload is missing.");
                long length=br.ReadInt64();byte[] expected=br.ReadBytes(32);
                if(length<=0||length>source.Length-48)throw new InvalidDataException("The installer payload is truncated.");
                source.Position=source.Length-48-length;
                using(var output=File.Create(zip))using(var hash=SHA256.Create()) {
                    byte[] buffer=new byte[131072];long remaining=length;
                    while(remaining>0) {int n=source.Read(buffer,0,(int)Math.Min(buffer.Length,remaining));if(n==0)throw new EndOfStreamException();output.Write(buffer,0,n);hash.TransformBlock(buffer,0,n,null,0);remaining-=n;}
                    hash.TransformFinalBlock(new byte[0],0,0);
                    if(!hash.Hash.SequenceEqual(expected))throw new InvalidDataException("The installer checksum does not match. Copy the installer again.");
                }
            }
            using(var archive=ZipFile.OpenRead(zip)) {
                int done=0;
                foreach(var entry in archive.Entries) {
                    string target=SafePath(stage,entry.FullName);
                    if(entry.FullName.EndsWith("/")){Directory.CreateDirectory(target);continue;}
                    Directory.CreateDirectory(Path.GetDirectoryName(target));entry.ExtractToFile(target,true);
                    done++;if(progress!=null)progress(5+done*45/Math.Max(1,archive.Entries.Count),"Unpacking application and HD textures...");
                }
            }
            File.Delete(zip);return temp;
        }catch{try{Directory.Delete(temp,true);}catch{}throw;}
    }
    static bool Config(string relative) {return relative.StartsWith(@"Emu\user\config\",StringComparison.OrdinalIgnoreCase);}
    internal static void Install(string destination,string rom,bool test,Action<int,string> progress) {
        destination=CanonicalRoot(destination);CheckNotRunning(destination);
        if(!Bundled)ValidateRom(rom);
        if(progress!=null)progress(1,"Checking the installer payload...");
        string temp=ExtractPayload(progress);
        try {
            string stage=Path.Combine(temp,"files");
            if(Bundled)ValidateRom(Path.Combine(stage,@"Game\DrMario.3ds"));
            Directory.CreateDirectory(destination);var owned=new List<string>();
            var files=Directory.GetFiles(stage,"*",SearchOption.AllDirectories);
            int done=0;
            foreach(string file in files) {
                string relative=file.Substring(stage.Length+1),target=SafePath(destination,relative);
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                if(!Config(relative)||!File.Exists(target))File.Copy(file,target,true);
                if(!Config(relative))owned.Add(relative);
                done++;if(progress!=null)progress(50+done*40/Math.Max(1,files.Length),"Installing files...");
            }
            if(!Bundled) {
                string target=SafePath(destination,@"Game\DrMario.3ds");Directory.CreateDirectory(Path.GetDirectoryName(target));
                if(!Path.GetFullPath(rom).Equals(target,StringComparison.OrdinalIgnoreCase)) {
                    string pending=target+".new";File.Copy(rom,pending,true);ValidateRom(pending);
                    if(File.Exists(target))File.Replace(pending,target,null);else File.Move(pending,target);
                }
                owned.Add(@"Game\DrMario.3ds");
            }
            string config=SafePath(destination,@"Emu\user\config\qt-config.ini");
            if(!WritePrivateProfileString("UI",@"Paths\language","en",config)||!WritePrivateProfileString("UI",@"Paths\language\default","false",config))
                throw new Exception("The English interface could not be selected.");
            File.WriteAllLines(Path.Combine(destination,"install-manifest.txt"),owned.Distinct().OrderBy(s=>s).ToArray(),new UTF8Encoding(false));
            File.WriteAllText(Path.Combine(destination,"product-id.txt"),ProductId);
            if(test)File.WriteAllText(Path.Combine(destination,"test-install.marker"),"Workspace verification only");
            else Register(destination);
            if(progress!=null)progress(100,"Installation complete.");
        } finally {try{Directory.Delete(temp,true);}catch{}}
    }
    static void Shortcut(dynamic shell,string path,string target,string args,string root) {
        dynamic item=shell.CreateShortcut(path);item.TargetPath=target;item.Arguments=args;item.WorkingDirectory=root;
        item.IconLocation=Path.Combine(root,"DrMario.exe")+",0";item.Save();Marshal.FinalReleaseComObject(item);
    }
    static void Register(string root) {
        string menu=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs),"Dr. Mario HD PC-Port");Directory.CreateDirectory(menu);
        dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        try {
            Shortcut(shell,Path.Combine(menu,Title+".lnk"),Path.Combine(root,"DrMario.exe"),"",root);
            Shortcut(shell,Path.Combine(menu,"Settings.lnk"),Path.Combine(root,"DrMario.exe"),"--settings",root);
            Shortcut(shell,Path.Combine(menu,"About.lnk"),Path.Combine(root,"DrMario.exe"),"--about",root);
            Shortcut(shell,Path.Combine(menu,"Installation and Setup.lnk"),Path.Combine(root,@"Documentation\Installation-and-Setup.html"),"",root);
            Shortcut(shell,Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),"Dr. Mario HD PC-Port.lnk"),Path.Combine(root,"DrMario.exe"),"",root);
        }finally{Marshal.FinalReleaseComObject(shell);}
        using(var key=Registry.CurrentUser.CreateSubKey(RegPath))key.SetValue("InstallDir",root);
        using(var key=Registry.CurrentUser.CreateSubKey(UninstallKey)) {
            key.SetValue("DisplayName",Title);key.SetValue("DisplayVersion",Version);key.SetValue("Publisher","edremix");key.SetValue("InstallLocation",root);
            key.SetValue("UninstallString","\""+Path.Combine(root,"Uninstall.exe")+"\"");key.SetValue("DisplayIcon",Path.Combine(root,"DrMario.exe"));
            key.SetValue("NoModify",1,RegistryValueKind.DWord);key.SetValue("NoRepair",1,RegistryValueKind.DWord);
        }
    }
    static int RunUninstaller(string[] args,bool silent) {
        string root=Option(args,"UNINSTALLFROM");
        if(root.Length==0) {
            root=CanonicalRoot(AppDomain.CurrentDomain.BaseDirectory);
            if(!silent && MessageBox.Show("Uninstall "+Title+"?\n\nExternal save data and user configuration will be kept.","Uninstall",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes)return 0;
            string copy=Path.Combine(Path.GetTempPath(),"DrMarioUninstall-"+Guid.NewGuid().ToString("N")+".exe");File.Copy(Application.ExecutablePath,copy);
            string command="/UNINSTALLFROM=\""+root+"\" /WAITPID="+Process.GetCurrentProcess().Id+(silent?" /S":"");
            Process.Start(new ProcessStartInfo(copy,command){UseShellExecute=false,CreateNoWindow=silent});return 0;
        }
        int pid;if(Int32.TryParse(Option(args,"WAITPID"),out pid))try {using(var p=Process.GetProcessById(pid))p.WaitForExit(30000);}catch(ArgumentException){}
        root=CanonicalRoot(root);CheckNotRunning(root);
        if(File.ReadAllText(Path.Combine(root,"product-id.txt"))!=ProductId)throw new Exception("This folder is not a matching Dr. Mario installation.");
        var files=File.ReadAllLines(Path.Combine(root,"install-manifest.txt"));
        // Validate the entire manifest before deleting any file.
        var paths=files.Select(s=>SafePath(root,s)).ToArray();
        bool test=File.Exists(Path.Combine(root,"test-install.marker"));
        if(!test) {
            string registered="";using(var key=Registry.CurrentUser.OpenSubKey(RegPath))if(key!=null)registered=(string)key.GetValue("InstallDir","");
            if(root.Equals(registered,StringComparison.OrdinalIgnoreCase)) {
                string menu=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs),"Dr. Mario HD PC-Port");
                foreach(string name in new[]{Title+".lnk","Settings.lnk","About.lnk","Installation and Setup.lnk"})File.Delete(Path.Combine(menu,name));
                if(Directory.Exists(menu)&&!Directory.EnumerateFileSystemEntries(menu).Any())Directory.Delete(menu);
                File.Delete(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),"Dr. Mario HD PC-Port.lnk"));
                Registry.CurrentUser.DeleteSubKeyTree(UninstallKey,false);Registry.CurrentUser.DeleteSubKeyTree(RegPath,false);
            }
        }
        foreach(string file in paths)File.Delete(file);
        foreach(string name in new[]{"install-manifest.txt","product-id.txt","test-install.marker"})File.Delete(Path.Combine(root,name));
        // Only remove known directories when empty; keep generated data and user files.
        var folders=paths.Select(s=>Path.GetDirectoryName(s)).Distinct().OrderByDescending(s=>s.Length).ToArray();
        foreach(string folder in folders) {string current=folder;while(current.StartsWith(root+"\\",StringComparison.OrdinalIgnoreCase)) {if(Directory.Exists(current)&&!Directory.EnumerateFileSystemEntries(current).Any())Directory.Delete(current);current=Path.GetDirectoryName(current);}}
        if(Directory.Exists(root)&&!Directory.EnumerateFileSystemEntries(root).Any())Directory.Delete(root);
        if(!silent)MessageBox.Show("Uninstallation complete. Your external save data and configuration have been kept.",Title);return 0;
    }
}

internal sealed class SetupForm:Form {
    readonly TextBox destination=new TextBox(),rom=new TextBox();readonly ProgressBar progress=new ProgressBar();
    readonly Label status=new Label();readonly Button install=new Button();readonly Button cancel=new Button();
    readonly Button browseDestination=new Button(),browseRom=new Button();
    public SetupForm(string target,string source) {
        Text="Dr. Mario HD PC-Port "+Program.Version+" Setup";ClientSize=new Size(720,470);Font=new Font("Segoe UI",10);StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedDialog;MaximizeBox=false;Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        var title=new Label{Text=Program.Title,Font=new Font("Segoe UI",16,FontStyle.Bold),ForeColor=Color.FromArgb(0,87,101),Location=new Point(24,20),Size=new Size(672,62)};Controls.Add(title);
        Controls.Add(new Label{Text="Release "+Program.Version+" | Windows x64 | "+(Program.Bundled?"With ROM":"ROM Import")+"\nIncludes Citra and all 428 HD textures.",Location=new Point(24,88),Size=new Size(672,52)});
        Controls.Add(new Label{Text="Installation folder",Location=new Point(24,148),AutoSize=true});
        destination.Text=target;destination.SetBounds(24,174,565,28);Controls.Add(destination);
        browseDestination.Text="Browse...";browseDestination.SetBounds(600,172,96,30);browseDestination.Click+=delegate{using(var dialog=new FolderBrowserDialog{Description="Choose the Dr. Mario installation folder",SelectedPath=destination.Text,ShowNewFolderButton=true})if(dialog.ShowDialog(this)==DialogResult.OK)destination.Text=dialog.SelectedPath;};Controls.Add(browseDestination);
        Controls.Add(new Label{Text=Program.Bundled?"The ROM is included in this installer.":"Dr. Mario ROM (.3ds, .cci or .cxi)",Location=new Point(24,222),Size=new Size(672,24)});
        rom.Text=source;rom.SetBounds(24,250,565,28);rom.Enabled=!Program.Bundled;Controls.Add(rom);
        browseRom.Text="Browse...";browseRom.Enabled=!Program.Bundled;browseRom.SetBounds(600,248,96,30);
        browseRom.Click+=delegate {using(var dialog=new OpenFileDialog{Title="Select your Dr. Mario: Miracle Cure ROM",Filter="3DS ROM files|*.3ds;*.cci;*.cxi|All files|*.*",CheckFileExists=true})if(dialog.ShowDialog(this)==DialogResult.OK)rom.Text=dialog.FileName;};Controls.Add(browseRom);
        Controls.Add(new Label{Text=Program.Bundled?"Close the game before updating. Existing settings and external saves are kept.":"Setup checks the game title ID and copies the selected ROM into the installation.\nThe source ROM stays in place. Close the game before updating.",Location=new Point(24,290),Size=new Size(672,50)});
        progress.SetBounds(24,350,672,20);Controls.Add(progress);status.SetBounds(24,376,672,24);status.Text="Ready to install.";Controls.Add(status);
        install.Text="Install";install.SetBounds(480,420,104,32);install.Click+=InstallClicked;Controls.Add(install);
        cancel.Text="Cancel";cancel.SetBounds(594,420,102,32);cancel.Click+=delegate{Close();};Controls.Add(cancel);
        FormClosing+=delegate(object s,FormClosingEventArgs args){if(!cancel.Enabled)args.Cancel=true;};
    }
    async void InstallClicked(object sender,EventArgs e) {
        try {
            if(!Program.Bundled)Program.ValidateRom(rom.Text);
            string target=destination.Text,source=rom.Text;
            install.Enabled=cancel.Enabled=destination.Enabled=rom.Enabled=browseDestination.Enabled=browseRom.Enabled=false;
            var updates=new Progress<Tuple<int,string>>(p=>{progress.Value=p.Item1;status.Text=p.Item2;});
            await Task.Run(()=>Program.Install(target,source,false,(n,text)=>((IProgress<Tuple<int,string>>)updates).Report(Tuple.Create(n,text))));
            status.Text="Installation complete. Use the desktop or Start menu shortcuts.";cancel.Text="Close";cancel.Enabled=true;
            install.Text="Open guide";install.Enabled=true;install.Click-=InstallClicked;
            install.Click+=delegate{Process.Start(Path.Combine(target,@"Documentation\Installation-and-Setup.html"));};
        }catch(Exception error) {
            MessageBox.Show(this,error.Message,"Installation could not be completed",MessageBoxButtons.OK,MessageBoxIcon.Error);
            install.Enabled=cancel.Enabled=destination.Enabled=browseDestination.Enabled=true;rom.Enabled=browseRom.Enabled=!Program.Bundled;
        }
    }
}
