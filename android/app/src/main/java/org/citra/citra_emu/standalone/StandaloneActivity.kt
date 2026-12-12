/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.Gravity
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.ScrollView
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
    private var confirmPressed = false
    private val menuInput = MenuInput()
    private val buttons = ArrayList<Button>()
    private val fromLauncher get() = intent.getStringExtra("RECOMPLAUNCHER") == "1"
    private val preferences get() = PreferenceManager.getDefaultSharedPreferences(this)
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        launched = state?.getBoolean("game_launched", false) ?: false
        val padding = (16 * resources.displayMetrics.density).toInt()
        val outer = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL
            setPadding(padding, padding, padding, padding); setBackgroundColor(Color.rgb(224, 249, 247)) }
        val iconSize = (96 * resources.displayMetrics.density).toInt()
        outer.addView(ImageView(this).apply { setImageResource(R.mipmap.standalone_icon) }, LinearLayout.LayoutParams(iconSize,iconSize))
        outer.addView(TextView(this).apply { text = "Dr. Mario"; textSize = 30f; setTextColor(Color.rgb(0,70,85)); gravity = Gravity.CENTER })
        status = TextView(this).apply { textSize = 16f; gravity = Gravity.CENTER; setTextColor(Color.rgb(0,70,85)); setPadding(0,24,0,24) }; outer.addView(status)
        spinner = ProgressBar(this); outer.addView(spinner)
        fun addButton(label: Int, action: () -> Unit): Button {
            val button = Button(this).apply { text = getString(label); id = View.generateViewId(); isFocusable = true
                setOnClickListener { if (!busy) action() } }
            buttons.add(button); outer.addView(button, LinearLayout.LayoutParams(-1,-2))
            return button
        }
        play = addButton(R.string.standalone_play) { launchGame() }
        choose = addButton(R.string.standalone_choose_rom) { pickRom() }
        settings = addButton(R.string.standalone_settings) { SettingsActivity.launch(this@StandaloneActivity, SettingsFile.FILE_NAME_CONFIG, "") }
        addButton(R.string.standalone_map_gamepad) {
            if (!busy) SettingsActivity.launch(this@StandaloneActivity, Settings.SECTION_CONTROLS, "")
        }
        addButton(R.string.standalone_test_gamepad) {
            if (!busy) startActivity(Intent(this@StandaloneActivity, GamepadTestActivity::class.java))
        }
        addButton(if (fromLauncher) R.string.standalone_return_library else R.string.standalone_exit) { finish() }
        outer.addView(TextView(this).apply { text = getString(R.string.standalone_cloud_hint); textSize = 14f
            gravity = Gravity.CENTER; setPadding(0,padding,0,padding) })
        buttons.forEachIndexed { index, button ->
            button.nextFocusUpId = buttons[(index + buttons.size - 1) % buttons.size].id
            button.nextFocusDownId = buttons[(index + 1) % buttons.size].id
        }
        setContentView(ScrollView(this).apply { isFillViewport = true; addView(outer) })
        val allowAuto = state == null && !preferences.getBoolean("standalone_launch_pending", false)
        prepare(allowAuto)
    }
    private fun setBusy(value: Boolean, message: String) {
        busy = value; status.text = message; spinner.visibility = if (value) android.view.View.VISIBLE else android.view.View.GONE
        buttons.forEach { it.isEnabled = !value }
        play.isEnabled = !value && StandaloneStorage.game(this).exists()
        if (!value) (if (play.isEnabled) play else choose).requestFocus()
    }
    private fun prepare(auto: Boolean) {
        setBusy(true, getString(R.string.standalone_preparing_hd))
        Thread {
            try {
                StandaloneStorage.installHd(this) { text -> runOnUiThread { if (!isDestroyed) status.text = text } }
                if (BuildConfig.BUNDLED_ROM && !StandaloneStorage.game(this).exists()) {
                    runOnUiThread { if (!isDestroyed) status.text = getString(R.string.standalone_preparing_game) }
                    val hash = assets.open("standalone/rom.sha256").bufferedReader().use { it.readText().trim() }
                    StandaloneStorage.importGame(this, assets.open("standalone/DrMario.3ds"), hash)
                }
                if (StandaloneStorage.game(this).exists()) SafeFiles.inspectRom(StandaloneStorage.game(this))
                runOnUiThread {
                    if (!isDestroyed) { setBusy(false, getString(if (StandaloneStorage.game(this).exists()) R.string.standalone_ready else R.string.standalone_choose_hint))
                        if (auto && StandaloneStorage.game(this).exists()) launchGame()
                    }
                }
            } catch (e: Exception) { runOnUiThread { if (!isDestroyed) { setBusy(false, getString(R.string.standalone_setup_failed)); showError(e) } } }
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
        setBusy(true, getString(R.string.standalone_importing))
        Thread {
            try {
                val input = contentResolver.openInputStream(uri) ?: throw IllegalArgumentException(getString(R.string.standalone_open_failed))
                StandaloneStorage.importGame(this, input)
                runOnUiThread { if (!isDestroyed) { setBusy(false, getString(R.string.standalone_ready)); launchGame() } }
            } catch (e: Exception) { runOnUiThread { if (!isDestroyed) { setBusy(false, getString(R.string.standalone_choose_hint)); showError(e) } } }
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
            startActivity(Intent(this, EmulationActivity::class.java).putExtra("game", game)
                .putExtra("RECOMPLAUNCHER", if (fromLauncher) "1" else "0"))
        } catch (e: Exception) { showError(e) }
    }
    override fun onResume() {
        super.onResume()
        if (launched) {
            launched = false
            preferences.edit().putBoolean("standalone_launch_pending", false).apply()
            if (fromLauncher) returnToLibraryWhenStopped()
        }
    }
    override fun onSaveInstanceState(state: Bundle) {
        state.putBoolean("game_launched", launched)
        super.onSaveInstanceState(state)
    }
    override fun onPause() {
        confirmPressed = false; menuInput.reset()
        super.onPause()
    }
    private fun returnToLibraryWhenStopped() {
        setBusy(true, getString(R.string.standalone_finishing))
        val handler = Handler(Looper.getMainLooper())
        var attempts = 0
        val check = object : Runnable {
            override fun run() {
                if (isDestroyed || isFinishing) return
                if (!NativeLibrary.isRunning()) { finish(); return }
                if (++attempts < 100) handler.postDelayed(this, 100)
                else setBusy(false, getString(R.string.standalone_still_running))
            }
        }
        handler.post(check)
    }
    override fun dispatchKeyEvent(event: KeyEvent): Boolean {
        if (event.keyCode == KeyEvent.KEYCODE_BUTTON_A) {
            if (event.action == KeyEvent.ACTION_DOWN && event.repeatCount == 0) confirmPressed = !busy
            if (event.action == KeyEvent.ACTION_UP) {
                if (confirmPressed && !busy) currentFocus?.performClick()
                confirmPressed = false
            }
            return true
        }
        if (event.keyCode == KeyEvent.KEYCODE_BUTTON_B) {
            if (event.action == KeyEvent.ACTION_UP && !busy) finish()
            return true
        }
        return super.dispatchKeyEvent(event)
    }
    override fun dispatchGenericMotionEvent(event: MotionEvent): Boolean {
        if (event.source and InputDevice.SOURCE_CLASS_JOYSTICK != 0 && event.action == MotionEvent.ACTION_MOVE) {
            val direction = menuInput.direction(event.getAxisValue(MotionEvent.AXIS_X), event.getAxisValue(MotionEvent.AXIS_Y),
                event.getAxisValue(MotionEvent.AXIS_HAT_X), event.getAxisValue(MotionEvent.AXIS_HAT_Y), event.eventTime)
            if (!busy && direction != 0) currentFocus?.focusSearch(direction)?.requestFocus()
            return true
        }
        return super.dispatchGenericMotionEvent(event)
    }
    @Deprecated("Framework Activity back callback")
    override fun onBackPressed() { if (!busy) finish() }
    private fun showError(error: Exception) {
        AlertDialog.Builder(this).setTitle("Dr. Mario").setMessage(error.message ?: getString(R.string.standalone_setup_failed)).setPositiveButton("OK", null).show()
    }
}
