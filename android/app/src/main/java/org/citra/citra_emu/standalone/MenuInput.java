/* SPDX-License-Identifier: GPL-2.0-or-later */
package org.citra.citra_emu.standalone;

/** Focus navigation only; never used for emulated game controls. */
public final class MenuInput {
    private int lastDirection;
    private long lastMove;
    public void reset() { lastDirection=0; lastMove=0; }
    public int direction(float x,float y,float hatX,float hatY,long time) {
        if(Math.abs(hatX)>0.5f || Math.abs(hatY)>0.5f) { x=hatX; y=hatY; }
        int next=0;
        if(Math.abs(y)>=Math.abs(x) && Math.abs(y)>0.5f)next=y<0 ? 33 : 130; // View.FOCUS_UP/DOWN
        else if(Math.abs(x)>0.5f)next=x<0 ? 17 : 66; // View.FOCUS_LEFT/RIGHT
        if(next==0) { reset(); return 0; }
        if(next!=lastDirection || time<lastMove || time-lastMove>=180) {
            lastDirection=next; lastMove=time; return next;
        }
        return 0;
    }
}
