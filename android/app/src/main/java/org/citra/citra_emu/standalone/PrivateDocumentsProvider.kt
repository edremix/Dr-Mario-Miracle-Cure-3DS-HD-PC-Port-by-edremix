/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone

import android.database.Cursor
import android.database.MatrixCursor
import android.os.CancellationSignal
import android.os.ParcelFileDescriptor
import android.provider.DocumentsContract.Document
import android.provider.DocumentsContract.Root
import android.provider.DocumentsProvider
import android.webkit.MimeTypeMap
import java.io.File
import java.io.FileNotFoundException

class PrivateDocumentsProvider : DocumentsProvider() {
    private fun root(): File = File(requireNotNull(context).filesDir, "citra-user").apply { mkdirs() }
    private fun file(id: String): File {
        if (id != "user" && !id.startsWith("user/")) throw FileNotFoundException("Invalid document")
        return SafeFiles.resolve(root(), if (id == "user") "" else id.substring(5))
    }
    private fun id(file: File): String = SafeFiles.relative(root(), file).let { if (it.isEmpty()) "user" else "user/$it" }
    private fun mime(file: File): String = if (file.isDirectory) Document.MIME_TYPE_DIR else
        MimeTypeMap.getSingleton().getMimeTypeFromExtension(file.extension.lowercase()) ?: "application/octet-stream"
    override fun onCreate(): Boolean { root(); return true }
    override fun queryRoots(projection: Array<out String>?): Cursor {
        val c = MatrixCursor(projection ?: arrayOf(Root.COLUMN_ROOT_ID, Root.COLUMN_DOCUMENT_ID, Root.COLUMN_TITLE,
            Root.COLUMN_FLAGS, Root.COLUMN_MIME_TYPES, Root.COLUMN_AVAILABLE_BYTES))
        val row = c.newRow()
        for (column in c.columnNames) row.add(column, when (column) {
            Root.COLUMN_ROOT_ID, Root.COLUMN_DOCUMENT_ID -> "user"
            Root.COLUMN_TITLE -> "Dr. Mario Daten"
            Root.COLUMN_FLAGS -> Root.FLAG_SUPPORTS_CREATE or Root.FLAG_LOCAL_ONLY or Root.FLAG_SUPPORTS_IS_CHILD
            Root.COLUMN_MIME_TYPES -> "*/*"
            Root.COLUMN_AVAILABLE_BYTES -> root().usableSpace
            else -> null
        })
        return c
    }
    private fun add(c: MatrixCursor, f: File) {
        if (!f.exists()) throw FileNotFoundException(f.name)
        val row = c.newRow()
        val flags = if (f == root()) Document.FLAG_DIR_SUPPORTS_CREATE else
            Document.FLAG_SUPPORTS_DELETE or Document.FLAG_SUPPORTS_RENAME or
                if (f.isDirectory) Document.FLAG_DIR_SUPPORTS_CREATE else Document.FLAG_SUPPORTS_WRITE
        for (column in c.columnNames) row.add(column, when (column) {
            Document.COLUMN_DOCUMENT_ID -> id(f)
            Document.COLUMN_DISPLAY_NAME -> if (f == root()) "Dr. Mario Daten" else f.name
            Document.COLUMN_MIME_TYPE -> mime(f)
            Document.COLUMN_SIZE -> if (f.isDirectory) 0L else f.length()
            Document.COLUMN_LAST_MODIFIED -> f.lastModified()
            Document.COLUMN_FLAGS -> flags
            else -> null
        })
    }
    private fun cursor(projection: Array<out String>?) = MatrixCursor(projection ?: arrayOf(Document.COLUMN_DOCUMENT_ID,
        Document.COLUMN_DISPLAY_NAME, Document.COLUMN_MIME_TYPE, Document.COLUMN_SIZE, Document.COLUMN_LAST_MODIFIED, Document.COLUMN_FLAGS))
    override fun queryDocument(documentId: String, projection: Array<out String>?): Cursor = cursor(projection).apply { add(this, file(documentId)) }
    override fun queryChildDocuments(parentDocumentId: String, projection: Array<out String>?, sortOrder: String?): Cursor =
        cursor(projection).apply { file(parentDocumentId).listFiles()?.sortedBy { it.name }?.forEach { add(this, it) } }
    override fun openDocument(documentId: String, mode: String, signal: CancellationSignal?): ParcelFileDescriptor =
        ParcelFileDescriptor.open(file(documentId), ParcelFileDescriptor.parseMode(mode))
    override fun getDocumentType(documentId: String): String = mime(file(documentId))
    override fun createDocument(parentDocumentId: String, mimeType: String, displayName: String): String {
        if (displayName.isBlank() || displayName in listOf(".", "..") || displayName.contains('/') || displayName.contains('\\'))
            throw FileNotFoundException("Invalid filename")
        val parent = file(parentDocumentId)
        if (!parent.isDirectory) throw FileNotFoundException("Missing parent")
        val target = SafeFiles.resolve(root(), SafeFiles.relative(root(), File(parent, displayName)))
        if (mimeType == Document.MIME_TYPE_DIR) { if (!target.isDirectory && !target.mkdirs()) throw FileNotFoundException("Create directory failed") }
        else if (!target.exists() && !target.createNewFile()) throw FileNotFoundException("Create file failed")
        return id(target)
    }
    override fun renameDocument(documentId: String, displayName: String): String {
        if (documentId == "user" || displayName.isBlank() || displayName in listOf(".", "..") || displayName.contains('/') || displayName.contains('\\'))
            throw FileNotFoundException("Invalid rename")
        val source = file(documentId); val target = File(source.parentFile, displayName)
        SafeFiles.resolve(root(), SafeFiles.relative(root(), target))
        if (target.exists() || !source.renameTo(target)) throw FileNotFoundException("Rename failed")
        return id(target)
    }
    override fun deleteDocument(documentId: String) {
        if (documentId == "user") throw FileNotFoundException("Cannot delete root")
        if (!file(documentId).deleteRecursively()) throw FileNotFoundException("Delete failed")
    }
    override fun isChildDocument(parentDocumentId: String, documentId: String): Boolean {
        val parent = file(parentDocumentId).canonicalFile; val child = file(documentId).canonicalFile
        return child == parent || child.path.startsWith(parent.path + File.separator)
    }
}
