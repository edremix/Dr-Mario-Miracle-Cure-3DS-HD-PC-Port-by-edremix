import org.citra.citra_emu.standalone.GamepadDefaults;
public class GamepadDefaultsTest {
    static int checks;
    static void check(boolean value) {if(!value)throw new AssertionError("Check "+(checks+1));checks++;}
    public static void main(String[] args) {
        int[][] buttons={{96,700},{97,701},{99,702},{100,703},{108,704},{109,705},{110,706},
            {104,707},{105,708},{19,709},{20,710},{21,711},{22,712},{102,773},{103,774}};
        for(int[] pair:buttons)check(GamepadDefaults.button(pair[0])==pair[1]);
        check(GamepadDefaults.button(24)==-1); // Volume must not become a game button.
        check(GamepadDefaults.button(4)==-1); // Android Back remains available.
        for(int axis:new int[]{0,1,11,14,15,16,17,18}) {
            check(GamepadDefaults.axisButton(axis)>=700);check(GamepadDefaults.orientation(axis)>=0&&GamepadDefaults.orientation(axis)<=1);
        }
        check(GamepadDefaults.axisButton(32)==-1);
        var state=new GamepadDefaults.DpadState();
        state.key(711,true);state.axes(0,0);check(state.pressed(711)); // Neutral axes cannot cancel held keys.
        state.axes(0,-1);check(state.pressed(711)&&state.pressed(709));
        state.key(711,false);check(!state.pressed(711)&&state.pressed(709));
        state.key(709,true);state.axes(0,0);check(state.pressed(709));
        state.key(709,false);check(!state.pressed(709));
        state.axes(1,1);check(state.pressed(712)&&state.pressed(710));
        state.clear();for(int button=709;button<=712;button++)check(!state.pressed(button));
        System.out.println("PASS: "+checks+" gamepad mapping and held-direction checks");
    }
}
