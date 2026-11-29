/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import androidx.preference.PreferenceManager
import org.citra.citra_emu.BuildConfig
import org.citra.citra_emu.CitraApplication
import org.citra.citra_emu.R
import org.citra.citra_emu.NativeLibrary
import org.citra.citra_emu.activities.EmulationActivity
import org.citra.citra_emu.features.settings.ui.SettingsActivity
import org.citra.citra_emu.features.settings.utils.SettingsFile
import org.citra.citra_emu.features.settings.model.Settings
import org.citra.citra_emu.model.Game
import org.citra.citra_emu.utils.DirectoryInitialization

class StandaloneActivity : Activity() {
    private lateinit var status: TextView
    private lateinit var spinner: ProgressBar
    private lateinit var play: Button
    private lateinit var choose: Button
    private lateinit var settings: Button
    private var launched = false
    private var busy = false
    private val preferences get() = PreferenceManager.getDefaultSharedPreferences(this)
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val outer = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            setPadding(40, 40, 40, 40); setBackgroundColor(Color.rgb(224, 249, 247)) }
        outer.addView(ImageView(this).apply { setImageResource(R.mipmap.standalone_icon) }, LinearLayout.LayoutParams(260,260))
        outer.addView(TextView(this).apply { text = "Dr. Mario"; textSize = 30f; setTextColor(Color.rgb(0,70,85)); gravity = Gravity.CENTER })
        status = TextView(this).apply { textSize = 16f; gravity = Gravity.CENTER; setTextColor(Color.rgb(0,70,85)); setPadding(0,24,0,24) }; outer.addView(status)
        spinner = ProgressBar(this); outer.addView(spinner)
        play = Button(this).apply { text = "Spiel starten"; setOnClickListener { launchGame() } }; outer.addView(play)
        choose = Button(this).apply { text = "ROM auswählen"; setOnClickListener { pickRom() } }; outer.addView(choose)
        settings = Button(this).apply { text = "Einstellungen"; setOnClickListener { SettingsActivity.launch(this@StandaloneActivity, SettingsFile.FILE_NAME_CONFIG, "") } }; outer.addView(settings)
        outer.addView(Button(this).apply { text = "Gamepad-Belegung"; setOnClickListener {
            if (!busy) SettingsActivity.launch(this@StandaloneActivity, Settings.SECTION_CONTROLS, "")
        } })
        outer.addView(Button(this).apply {text="Gamepad testen";setOnClickListener {
            if (!busy) startActivity(Intent(this@StandaloneActivity, GamepadTestActivity::class.java))
        } })
        setContentView(outer)
        val allowAuto = state == null && !preferences.getBoolean("standalone_launch_pending", false)
        prepare(allowAuto)
    }
    private fun setBusy(value: Boolean, message: String) {
        busy = value; status.text = message; spinner.visibility = if (value) android.view.View.VISIBLE else android.view.View.GONE
        play.isEnabled = !value && StandaloneStorage.game(this).exists(); choose.isEnabled = !value; settings.isEnabled = !value
    }
    private fun prepare(auto: Boolean) {
        setBusy(true, "HD-Grafiken werden vorbereitet …")
        Thread {
            try {
                StandaloneStorage.installHd(this) { text -> runOnUiThread { if (!isDestroyed) status.text = text } }
                if (BuildConfig.BUNDLED_ROM && !StandaloneStorage.game(this).exists()) {
                    runOnUiThread { if (!isDestroyed) status.text = "Spiel wird eingerichtet …" }
                    val hash = assets.open("standalone/rom.sha256").bufferedReader().use { it.readText().trim() }
                    StandaloneStorage.importGame(this, assets.open("standalone/DrMario.3ds"), hash)
                }
                if (StandaloneStorage.game(this).exists()) SafeFiles.inspectRom(StandaloneStorage.game(this))
                runOnUiThread {
                    if (!isDestroyed) { setBusy(false, if (StandaloneStorage.game(this).exists()) "Bereit" else "Wähle deine Dr.-Mario-ROM aus.")
                        if (auto && StandaloneStorage.game(this).exists()) launchGame()
                    }
                }
            } catch (e: Exception) { runOnUiThread { if (!isDestroyed) { setBusy(false, "Einrichtung nicht abgeschlossen."); showError(e) } } }
        }.start()
    }
    private fun pickRom() {
        startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT).apply { type = "*/*"; addCategory(Intent.CATEGORY_OPENABLE) }, 71)
    }
    @Deprecated("Legacy result callback required by framework Activity")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        val uri = data?.data ?: return
        if (requestCode != 71 || resultCode != RESULT_OK) return
        setBusy(true, "ROM wird importiert …")
        Thread {
            try {
                val input = contentResolver.openInputStream(uri) ?: throw IllegalArgumentException("Die Datei kann nicht geöffnet werden.")
                StandaloneStorage.importGame(this, input)
                runOnUiThread { if (!isDestroyed) { setBusy(false, "Bereit"); launchGame() } }
            } catch (e: Exception) { runOnUiThread { if (!isDestroyed) { setBusy(false, "Bitte eine passende ROM auswählen."); showError(e) } } }
        }.start()
    }
    private fun launchGame() {
        if (busy || NativeLibrary.isRunning()) return
        try {
            val file = StandaloneStorage.game(this); SafeFiles.inspectRom(file)
            check(DirectoryInitialization.areCitraDirectoriesReady()) { "Der App-Speicher konnte nicht eingerichtet werden." }
            // Setup writes files directly; discard the SAF listing cached before extraction.
            CitraApplication.documentsTree.setRoot(StandaloneStorage.tree(this))
            NativeLibrary.reloadSettings()
            val game = Game(title = "Dr. Mario: Miracle Cure", path = StandaloneStorage.document(this,file).toString(),
                titleId = SafeFiles.TITLE_ID, company = "Nintendo", filename = "DrMario.3ds")
            preferences.edit().putBoolean("standalone_launch_pending", true).commit(); launched = true
            startActivity(Intent(this, EmulationActivity::class.java).putExtra("game", game))
        } catch (e: Exception) { showError(e) }
    }
    override fun onResume() {
        super.onResume()
        if (launched) { launched = false; preferences.edit().putBoolean("standalone_launch_pending", false).apply() }
    }
    private fun showError(error: Exception) {
        AlertDialog.Builder(this).setTitle("Dr. Mario").setMessage(error.message ?: "Die Aktion konnte nicht abgeschlossen werden.").setPositiveButton("OK", null).show()
    }
}
