import cz.orbitos.shared.*;
public class PairingPinTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args){
  PairingPin p=new PairingPin();String pin=p.start(100);check(pin.matches("[0-9]{6}"));check(p.remaining(100)==120000);
  check(p.consume(pin,101));check(!p.consume(pin,102));
  pin=p.start(100);check(!p.consume(pin,120100));
  pin=p.start(100);String wrong=pin.equals("000000")?"000001":"000000";
  for(int i=0;i<5;i++)check(!p.consume(wrong,101+i));check(!p.consume(pin,107));
  pin=p.start(100);for(int i=0;i<4;i++)check(!p.consume("invalid",101+i));check(p.consume(pin,106));
  pin=p.start(100);p.cancel();check(!p.consume(pin,101));check(Link.validKey(PairingPin.newKey()));
  System.out.println("Pairing PIN tests passed");
 }
}
