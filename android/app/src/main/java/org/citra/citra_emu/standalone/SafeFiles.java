/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone;

import java.io.File;
import java.io.IOException;
import java.io.RandomAccessFile;

public final class SafeFiles {
    public static final long TITLE_ID = 0x000400000013BB00L;
    private SafeFiles() {}
    public static File resolve(File root, String relative) throws IOException {
        if (relative == null || relative.indexOf('\0') >= 0 || relative.indexOf('\\') >= 0 ||
                relative.startsWith("/") || relative.contains(":")) throw new IOException("Ungueltiger Dateipfad");
        File base = root.getCanonicalFile();
        File result = new File(base, relative).getCanonicalFile();
        if (!result.equals(base) && !result.getPath().startsWith(base.getPath() + File.separator))
            throw new IOException("Dateipfad liegt ausserhalb des App-Speichers");
        return result;
    }
    public static String relative(File root, File file) throws IOException {
        File base = root.getCanonicalFile(), target = file.getCanonicalFile();
        if (target.equals(base)) return "";
        if (!target.getPath().startsWith(base.getPath() + File.separator)) throw new IOException("Ungueltige Datei");
        return target.getPath().substring(base.getPath().length() + 1).replace(File.separatorChar, '/');
    }
    private static long read32(RandomAccessFile f) throws IOException {
        return (long)f.readUnsignedByte() | (long)f.readUnsignedByte()<<8 |
                (long)f.readUnsignedByte()<<16 | (long)f.readUnsignedByte()<<24;
    }
    private static boolean magic(RandomAccessFile f, long at, String value) throws IOException {
        if (at < 0 || at + 4 > f.length()) return false;
        f.seek(at);
        for (int i = 0; i < 4; i++) if (f.read() != value.charAt(i)) return false;
        return true;
    }
    public static long inspectRom(File file) throws IOException {
        try (RandomAccessFile f = new RandomAccessFile(file, "r")) {
            if (f.length() < 0x200) throw new IOException("Die ausgewaehlte Datei ist zu klein.");
            long base = 0;
            if (magic(f, 0x100, "NCSD")) {
                f.seek(0x120); base = read32(f) * 512L;
            }
            if (!magic(f, base + 0x100, "NCCH") || base + 0x120 > f.length())
                throw new IOException("Bitte eine Dr.-Mario-ROM im Format .3ds, .cci oder .cxi auswaehlen.");
            f.seek(base + 0x118); long low = read32(f), high = read32(f); long title = low | high << 32;
            if (title != TITLE_ID) throw new IOException("Diese ROM gehoert nicht zu Dr. Mario: Miracle Cure.");
            return title;
        }
    }
}
