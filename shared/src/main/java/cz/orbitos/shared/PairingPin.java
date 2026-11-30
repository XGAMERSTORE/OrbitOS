package cz.orbitos.shared;
import java.security.SecureRandom;
import java.util.Locale;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
/** A local, single-use authorization window. Never use the PIN as an encryption key. */
public final class PairingPin {
 public static final int MAGIC=0x8f4f5242;
 public static final long TTL_MS=120000;
 private final SecureRandom rng=new SecureRandom();
 private String pin="";private long expires;private int attempts;
 public synchronized String start(long now){pin=String.format(Locale.US,"%06d",rng.nextInt(1000000));expires=now+TTL_MS;attempts=0;return pin;}
 public synchronized void cancel(){pin="";expires=0;attempts=0;}
 public synchronized boolean active(long now){if(!pin.isEmpty()&&now>=expires)cancel();return !pin.isEmpty();}
 public synchronized long remaining(long now){return active(now)?expires-now:0;}
 public synchronized boolean consume(String value,long now){
  if(!active(now))return false;
  boolean ok=value!=null&&value.matches("[0-9]{6}")&&MessageDigest.isEqual(pin.getBytes(StandardCharsets.US_ASCII),value.getBytes(StandardCharsets.US_ASCII));
  if(ok||++attempts>=5)cancel();
  return ok;
 }
 public static String newKey(){byte[] raw=new byte[24];new SecureRandom().nextBytes(raw);StringBuilder b=new StringBuilder();for(byte v:raw)b.append(String.format(Locale.US,"%02x",v&255));return b.toString();}
}
