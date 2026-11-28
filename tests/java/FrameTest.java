import cz.orbitos.shared.*;import java.io.*;import java.nio.charset.StandardCharsets;import java.util.Arrays;
public class FrameTest {
 static final String KEY="0123456789abcdef0123456789abcdef0123456789abcdef";
 static int passed;interface Check{void run()throws Exception;}
 static void ok(boolean x){if(!x)throw new AssertionError();passed++;}
 static void reject(Check c)throws Exception{boolean rejected=false;try{c.run();}catch(Exception e){rejected=true;}ok(rejected);}
 static byte[] encode(byte[] data,boolean direction)throws Exception{ByteArrayOutputStream b=new ByteArrayOutputStream();Frame.send(new DataOutputStream(b),KEY,data,direction);return b.toByteArray();}
 static byte[] decode(byte[] bytes,String key,boolean response)throws Exception{return Frame.receive(new DataInputStream(new ByteArrayInputStream(bytes)),key,response);}
 public static void main(String[] args)throws Exception{
  byte[] msg="Ahoj, jak se máš? ❤️".getBytes(StandardCharsets.UTF_8),cipher=encode(msg,false);
  ok(Arrays.equals(msg,decode(cipher,KEY,false)));ok(Arrays.equals(msg,decode(encode(msg,true),KEY,true)));
  ok(!Arrays.equals(cipher,encode(msg,false)));reject(()->decode(cipher,KEY,true));reject(()->decode(cipher,KEY.replace('a','b'),false));
  byte[] corrupted=cipher.clone();corrupted[corrupted.length-1]^=1;reject(()->decode(corrupted,KEY,false));
  reject(()->decode(Arrays.copyOf(cipher,cipher.length-1),KEY,false));reject(()->decode(new byte[]{127,-1,-1,-1},KEY,false));
  reject(()->encode(new byte[Frame.MAX],false));ok(Arrays.equals(new byte[0],decode(encode(new byte[0],false),KEY,false)));
  ok(Arrays.equals(new byte[Frame.MAX-16],decode(encode(new byte[Frame.MAX-16],true),KEY,true)));
  ok(Link.validKey(KEY));ok(!Link.validKey("abc"));ok(!Link.validKey(KEY.toUpperCase()));ok(!Link.validKey(null));
  ok(Link.validAddress("01:23:45:67:89:AB"));ok(!Link.validAddress("01:23:45:67:89"));ok(!Link.validAddress(null));
  System.out.println("Frame and transport settings: "+passed+" checks passed");
 }
}
