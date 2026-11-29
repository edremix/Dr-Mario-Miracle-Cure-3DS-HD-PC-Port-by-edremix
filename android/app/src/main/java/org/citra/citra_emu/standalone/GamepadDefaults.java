/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone;

/** Android KeyEvent/MotionEvent IDs to Citra's Android input IDs.
 * Only used when the app has no explicit mapping for the input. */
public final class GamepadDefaults {
    private GamepadDefaults() {}
    public static int button(int key) {
        switch (key) {
            case 96: return 700; // BUTTON_A
            case 97: return 701; // BUTTON_B
            case 99: return 702; // BUTTON_X
            case 100: return 703; // BUTTON_Y
            case 108: return 704; // START
            case 109: return 705; // SELECT
            case 110: return 706; // MODE / HOME
            case 104: return 707; // L2 / ZL
            case 105: return 708; // R2 / ZR
            case 19: return 709; // DPAD_UP
            case 20: return 710;
            case 21: return 711;
            case 22: return 712;
            case 102: return 773; // L1 / L
            case 103: return 774; // R1 / R
            default: return -1;
        }
    }
    public static int axisButton(int axis) {
        switch (axis) {
            case 0: case 1: return 713; // X/Y -> Circle Pad
            case 11: case 14: return 718; // Z/RZ -> C-Stick
            case 15: case 16: return 780; // HAT_X/HAT_Y -> D-pad
            case 17: return 773; // LTRIGGER
            case 18: return 774; // RTRIGGER
            default: return -1;
        }
    }
    public static int orientation(int axis) {
        switch (axis) {
            case 0: case 11: case 15: case 17: case 18: return 0;
            case 1: case 14: case 16: return 1;
            default: return -1;
        }
    }
    public static String label(int button) {
        switch(button) {
            case 700:return "A"; case 701:return "B"; case 702:return "X";case 703:return "Y";
            case 704:return "Start";case 705:return "Select";case 706:return "Home";
            case 707:return "ZL";case 708:return "ZR";case 709:return "Oben";
            case 710:return "Unten";case 711:return "Links";case 712:return "Rechts";
            case 713:return "Circle Pad";case 718:return "C-Stick";
            case 773:return "L";case 774:return "R";case 780:return "Steuerkreuz";
            default:return "Unbelegt";
        }
    }
    /** Key-based and hat-based D-pad signals may coexist on Bluetooth controllers. */
    public static final class DpadState {
        private final boolean[] keys=new boolean[4],axes=new boolean[4];
        public void key(int button,boolean down) { if(button>=709 && button<=712)keys[button-709]=down; }
        public void axes(float x,float y) { axes[0]=y<0;axes[1]=y>0;axes[2]=x<0;axes[3]=x>0; }
        public boolean pressed(int button) {int i=button-709;return keys[i]||axes[i];}
        public void clear() {java.util.Arrays.fill(keys,false);java.util.Arrays.fill(axes,false);}
    }
}
