package cz.orbitos.shared;
import java.io.*;import java.security.*;import javax.crypto.*;import javax.crypto.spec.*;import java.nio.charset.StandardCharsets;
/** Bounded authenticated frames; direction is authenticated to prevent reflection. */
public final class Frame {
 public static final int MAX=65536;private static final SecureRandom RNG=new SecureRandom();
 private static byte[] crypt(int mode,String key,byte[] nonce,byte[] in,boolean response)throws Exception{
  if(!Link.validKey(key))throw new IOException("Invalid pairing key");
  Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(mode,new SecretKeySpec(MessageDigest.getInstance("SHA-256").digest(key.getBytes(StandardCharsets.UTF_8)),"AES"),new GCMParameterSpec(128,nonce));c.updateAAD(new byte[]{4,(byte)(response?1:0)});return c.doFinal(in);
 }
 public static void send(DataOutputStream out,String key,byte[] body,boolean response)throws Exception{
  if(body.length>MAX-16)throw new IOException("Frame too large");byte[] nonce=new byte[12];RNG.nextBytes(nonce);byte[] data=crypt(Cipher.ENCRYPT_MODE,key,nonce,body,response);out.writeInt(data.length);out.write(nonce);out.write(data);out.flush();
 }
 public static byte[] receive(DataInputStream in,String key,boolean response)throws Exception{
  int n=in.readInt();if(n<16||n>MAX)throw new IOException("Bad frame");byte[] nonce=new byte[12],data=new byte[n];in.readFully(nonce);in.readFully(data);return crypt(Cipher.DECRYPT_MODE,key,nonce,data,response);
 }
 private Frame(){}
}
