package cz.orbitos.watch;
import android.bluetooth.*;
import cz.orbitos.shared.*;
import org.json.JSONObject;
import java.io.IOException;
import java.util.concurrent.*;
/** Secure RFCOMM to a previously bonded Android phone. No discovery. */
final class BluetoothLink {
 static JSONObject request(String address,String key,JSONObject req)throws Exception{
  BluetoothAdapter adapter=BluetoothAdapter.getDefaultAdapter();
  if(adapter==null||!adapter.isEnabled())throw new IOException("Bluetooth disabled");
  if(!Link.validAddress(address))throw new IOException("Invalid Bluetooth address");
  BluetoothDevice device=adapter.getRemoteDevice(address);
  if(device.getBondState()!=BluetoothDevice.BOND_BONDED)throw new IOException("Pair the phone first");
  try(BluetoothSocket socket=device.createRfcommSocketToServiceRecord(Link.SERVICE)){
   ScheduledExecutorService timer=Executors.newSingleThreadScheduledExecutor();
   ScheduledFuture<?> timeout=timer.schedule(()->{try{socket.close();}catch(IOException ignored){}},12,TimeUnit.SECONDS);
   try{socket.connect();return Wire.exchange(socket.getInputStream(),socket.getOutputStream(),key,req);}
   finally{timeout.cancel(false);timer.shutdownNow();}
  }
 }
}
