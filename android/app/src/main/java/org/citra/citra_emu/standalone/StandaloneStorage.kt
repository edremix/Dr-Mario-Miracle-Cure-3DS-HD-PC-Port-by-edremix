/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone

import android.content.Context
import android.net.Uri
import android.provider.DocumentsContract
import androidx.preference.PreferenceManager
import org.json.JSONObject
import java.io.File
import java.io.InputStream
import java.security.MessageDigest
import java.util.zip.ZipInputStream

object StandaloneStorage {
    const val HD_VERSION = "0.3.1"
    fun root(context: Context) = File(context.filesDir, "citra-user").apply { mkdirs() }
    fun tree(context: Context): Uri = DocumentsContract.buildTreeDocumentUri(context.packageName + ".private", "user")
    fun document(context: Context, file: File): Uri = DocumentsContract.buildDocumentUriUsingTree(tree(context),
        SafeFiles.relative(root(context), file).let { if (it.isEmpty()) "user" else "user/$it" })
    fun configure(context: Context) {
        val root = root(context)
        File(root, "config").mkdirs(); File(root, "game").mkdirs()
        val config = File(root, "config/config.ini")
        if (!config.exists()) config.writeText("""
            [Core]
            use_cpu_jit=1
            [Renderer]
            graphics_api=2
            resolution_factor=3
            use_hw_shader=1
            use_disk_shader_cache=1
            use_frame_limit=1
            frame_limit=100
            texture_filter=0
            [Utility]
            custom_textures=1
            preload_textures=0
            async_custom_loading=1
            dump_textures=0
        """.trimIndent())
        PreferenceManager.getDefaultSharedPreferences(context).edit()
            .putString("CITRA_DIRECTORY", tree(context).toString())
            .putBoolean("FirstApplicationLaunch", false).apply()
    }
    fun game(context: Context) = File(root(context), "game/DrMario.3ds")
    private fun hex(bytes: ByteArray) = bytes.joinToString("") { "%02x".format(it) }
    fun installHd(context: Context, progress: (String) -> Unit) {
        val root = root(context); val marker = File(root, ".hd-$HD_VERSION")
        if (marker.exists()) return
        val hashes = JSONObject(context.assets.open("standalone/hd-hashes.json").bufferedReader().use { it.readText() })
        var count = 0
        ZipInputStream(context.assets.open("standalone/hd.zip")).use { zip ->
            while (true) {
                val entry = zip.nextEntry ?: break
                if (entry.isDirectory) { zip.closeEntry(); continue }
                if (!entry.name.startsWith("load/textures/000400000013BB00/") || !hashes.has(entry.name))
                    throw IllegalStateException("Ungueltiger HD-Paketinhalt")
                val target = SafeFiles.resolve(root, entry.name); target.parentFile!!.mkdirs()
                val temp = File(target.parentFile, target.name + ".part")
                val digest = MessageDigest.getInstance("SHA-256"); var total = 0L
                temp.outputStream().use { output ->
                    val buffer = ByteArray(65536)
                    while (true) { val n = zip.read(buffer); if (n < 0) break; total += n
                        if (total > 67108864L) throw IllegalStateException("HD-Datei ist zu gross")
                        output.write(buffer, 0, n); digest.update(buffer, 0, n)
                    }
                }
                zip.closeEntry()
                if (hex(digest.digest()) != hashes.getString(entry.name)) { temp.delete(); throw IllegalStateException("HD-Pruefsumme stimmt nicht") }
                if (target.exists() && !target.delete()) throw IllegalStateException("HD-Datei kann nicht ersetzt werden")
                if (!temp.renameTo(target)) throw IllegalStateException("HD-Datei kann nicht gespeichert werden")
                count++; if (count % 30 == 0) progress("HD-Grafiken werden eingerichtet … $count / ${hashes.length()}")
            }
        }
        if (count != hashes.length()) throw IllegalStateException("HD-Paket ist unvollstaendig")
        marker.writeText(HD_VERSION)
    }
    fun importGame(context: Context, input: InputStream, expectedHash: String? = null) {
        val target = game(context); val temp = File(target.parentFile, "DrMario.import")
        try {
            val digest = MessageDigest.getInstance("SHA-256"); var total = 0L
            input.use { source -> temp.outputStream().use { output ->
                val buffer = ByteArray(65536)
                while (true) { val n = source.read(buffer); if (n < 0) break; total += n
                    if (total > 1073741824L) throw IllegalArgumentException("Die ROM ist zu gross.")
                    output.write(buffer, 0, n); digest.update(buffer, 0, n)
                }
            } }
            SafeFiles.inspectRom(temp)
            if (expectedHash != null && hex(digest.digest()) != expectedHash) throw IllegalStateException("ROM-Pruefsumme stimmt nicht")
            if (target.exists() && !target.delete()) throw IllegalStateException("Die ROM kann nicht ersetzt werden.")
            if (!temp.renameTo(target)) throw IllegalStateException("Die ROM konnte nicht gespeichert werden.")
        } finally { temp.delete() }
    }
}
