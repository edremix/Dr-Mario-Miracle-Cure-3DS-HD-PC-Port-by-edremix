/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone

import android.app.Activity
import android.os.Bundle
import android.os.SystemClock
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.preference.PreferenceManager
import org.citra.citra_emu.features.settings.model.view.InputBindingSetting

class GamepadTestActivity : Activity() {
    private lateinit var output: TextView
    private val lines = ArrayDeque<String>()
    private var lastMotion = 0L
    private fun show(line: String) { lines.addFirst(line); while(lines.size > 12) lines.removeLast(); output.text=lines.joinToString("\n\n") }
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val layout=LinearLayout(this).apply { orientation=LinearLayout.VERTICAL;setPadding(28,36,28,20) }
        layout.addView(TextView(this).apply { text="Gamepad-Test\nDrücke Tasten und bewege Sticks und Steuerkreuz.";textSize=21f })
        layout.addView(Button(this).apply {text="Zurück";setOnClickListener{finish()} })
        output=TextView(this).apply {textSize=15f};layout.addView(output);setContentView(layout)
        val names=InputDevice.getDeviceIds().toList().mapNotNull {InputDevice.getDevice(it)}
            .filter {it.supportsSource(InputDevice.SOURCE_GAMEPAD)||it.supportsSource(InputDevice.SOURCE_JOYSTICK)}.map {it.name}
        show(if(names.isEmpty()) "Noch kein Gamepad erkannt. Verbinde es per Bluetooth." else "Verbunden: ${names.joinToString()}")
    }
    override fun dispatchKeyEvent(event: KeyEvent): Boolean {
        if(event.keyCode==KeyEvent.KEYCODE_BACK) return super.dispatchKeyEvent(event)
        val device=event.device ?: return super.dispatchKeyEvent(event)
        if(!device.supportsSource(InputDevice.SOURCE_GAMEPAD)&&!device.supportsSource(InputDevice.SOURCE_JOYSTICK)&&
            event.source and InputDevice.SOURCE_DPAD != InputDevice.SOURCE_DPAD) return super.dispatchKeyEvent(event)
        val prefs=PreferenceManager.getDefaultSharedPreferences(this)
        val code=prefs.getInt(InputBindingSetting.getInputButtonKey(event.keyCode),GamepadDefaults.button(event.keyCode))
        if(event.repeatCount==0) show("${device.name}: ${KeyEvent.keyCodeToString(event.keyCode)} ${if(event.action==KeyEvent.ACTION_DOWN) "gedrückt" else "losgelassen"}\n→ 3DS ${GamepadDefaults.label(code)}")
        return true
    }
    override fun dispatchGenericMotionEvent(event: MotionEvent): Boolean {
        if(event.source and InputDevice.SOURCE_CLASS_JOYSTICK==0 &&
            event.source and InputDevice.SOURCE_GAMEPAD!=InputDevice.SOURCE_GAMEPAD) return super.dispatchGenericMotionEvent(event)
        val input=event.device ?: return false
        if(SystemClock.uptimeMillis()-lastMotion<150) return true
        val active=input.motionRanges.mapNotNull {range-> val value=event.getAxisValue(range.axis)
            if(kotlin.math.abs(value)>0.2f) "${MotionEvent.axisToString(range.axis)}=${"%.2f".format(value)}" else null }
        if(active.isNotEmpty()) {lastMotion=SystemClock.uptimeMillis();show("${input.name}: ${active.joinToString()}")}
        return true
    }
}
