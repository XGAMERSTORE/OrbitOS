package cz.orbitos.watch;
import android.bluetooth.*;
import cz.orbitos.shared.*;
import org.json.JSONObject;
import java.io.*;
import java.util.concurrent.*;
/** Secure RFCOMM to a previously bonded Android phone. No discovery. */
final class BluetoothLink {
 interface Exchange<T>{T run(InputStream in,OutputStream out)throws Exception;}
 static JSONObject request(String address,String key,JSONObject req)throws Exception{return connect(address,(in,out)->Wire.exchange(in,out,key,req));}
 static String pair(String address,String pin)throws Exception{
  if(!pin.matches("[0-9]{6}"))throw new IOException("Invalid PIN");
  return connect(address,(in,out)->{DataOutputStream d=new DataOutputStream(out);d.writeInt(PairingPin.MAGIC);d.write(pin.getBytes(java.nio.charset.StandardCharsets.US_ASCII));d.flush();DataInputStream response=new DataInputStream(in);if(!response.readBoolean())throw new IOException("PIN rejected");String key=response.readUTF();if(!Link.validKey(key))throw new IOException("Invalid key");return key;});
 }
 private static <T> T connect(String address,Exchange<T> operation)throws Exception{
  BluetoothAdapter adapter=BluetoothAdapter.getDefaultAdapter();
  if(adapter==null||!adapter.isEnabled())throw new IOException("Bluetooth disabled");
  if(!Link.validAddress(address))throw new IOException("Invalid Bluetooth address");
  BluetoothDevice device=adapter.getRemoteDevice(address);
  if(device.getBondState()!=BluetoothDevice.BOND_BONDED)throw new IOException("Pair the phone first");
  try(BluetoothSocket socket=device.createRfcommSocketToServiceRecord(Link.SERVICE)){
   ScheduledExecutorService timer=Executors.newSingleThreadScheduledExecutor();
   ScheduledFuture<?> timeout=timer.schedule(()->{try{socket.close();}catch(IOException ignored){}},12,TimeUnit.SECONDS);
   try{socket.connect();return operation.run(socket.getInputStream(),socket.getOutputStream());}
   finally{timeout.cancel(false);timer.shutdownNow();}
  }
 }
}
