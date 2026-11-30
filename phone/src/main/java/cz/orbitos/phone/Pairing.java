package cz.orbitos.phone;
import android.content.SharedPreferences;
import android.os.SystemClock;
import java.io.*;
import cz.orbitos.shared.PairingPin;
/** This endpoint may only be called on the authenticated, bonded RFCOMM transport. */
final class Pairing {
 static final PairingPin PIN=new PairingPin();
 static void handle(DataInputStream in,DataOutputStream out,SharedPreferences prefs)throws IOException{
  byte[] digits=new byte[6];in.readFully(digits);
  synchronized(PIN){
   if(!PIN.consume(new String(digits,java.nio.charset.StandardCharsets.US_ASCII),SystemClock.elapsedRealtime())){out.writeBoolean(false);out.flush();return;}
   String key=PairingPin.newKey();
   if(!prefs.edit().putString("key",key).remove("lastSync").commit()){out.writeBoolean(false);out.flush();return;}
   out.writeBoolean(true);out.writeUTF(key);out.flush();
  }
 }
 private Pairing(){}
}
