import org.citra.citra_emu.standalone.MenuInput;
public final class MenuInputTest {
    static int checks;
    static void expect(int actual,int expected) {
        checks++;if(actual!=expected)throw new AssertionError(actual+" != "+expected);
    }
    public static void main(String[] args) {
        MenuInput input=new MenuInput();
        expect(input.direction(0,0,0,0,0),0);
        expect(input.direction(0,-1,0,0,1),33);
        expect(input.direction(0,-1,0,0,2),0);
        expect(input.direction(0,-1,0,0,180),0);
        expect(input.direction(0,-1,0,0,181),33);
        expect(input.direction(0,0,0,0,182),0);
        expect(input.direction(0,-1,0,0,183),33);
        expect(input.direction(0,1,0,0,184),130);
        expect(input.direction(-1,0,0,0,185),17);
        expect(input.direction(1,0,0,0,186),66);
        expect(input.direction(0,0,0,-1,187),33);
        expect(input.direction(1,0,0,1,188),130); // Hat wins over stick drift.
        expect(input.direction(0,0,-1,0,189),17);
        expect(input.direction(0,0,1,0,190),66);
        expect(input.direction(.3f,.4f,0,0,191),0);
        expect(input.direction(.5f,.5f,0,0,192),0);
        expect(input.direction(.8f,.9f,0,0,193),130);
        expect(input.direction(.9f,.8f,0,0,194),66);
        expect(input.direction(.9f,.8f,0,0,1),66); // Time reset cannot freeze navigation.
        input.reset();expect(input.direction(1,0,0,0,2),66);
        expect(input.direction(Float.NaN,Float.NaN,0,0,3),0);
        System.out.println("Menu input: "+checks+" checks passed");
    }
}
