package cz.orbitos.phone;
import android.bluetooth.*;
import java.io.*;
import java.util.concurrent.*;
import cz.orbitos.shared.*;
/** Only bonded peers, authenticated encrypted frames, bounded read time. */
final class BluetoothServer implements AutoCloseable {
 interface Handler {void handle(InputStream in,OutputStream out)throws Exception;}
 private final Handler handler;
 private final ScheduledExecutorService timer=Executors.newSingleThreadScheduledExecutor();
 private volatile boolean closed;private BluetoothServerSocket server;private BluetoothSocket peer;
 BluetoothServer(Handler handler){this.handler=handler;}
 void run(){while(!closed){try{
  BluetoothAdapter adapter=BluetoothAdapter.getDefaultAdapter();
  if(adapter==null)return;
  if(!adapter.isEnabled()){pause();continue;}
  try(BluetoothServerSocket listener=adapter.listenUsingRfcommWithServiceRecord("Orbit Bridge",Link.SERVICE)){
   synchronized(this){if(closed)return;server=listener;}
   while(!closed){try(BluetoothSocket socket=listener.accept()){
    synchronized(this){if(closed)return;peer=socket;}
    if(socket.getRemoteDevice().getBondState()!=BluetoothDevice.BOND_BONDED)continue;
    ScheduledFuture<?> deadline=timer.schedule(()->quiet(socket),10,TimeUnit.SECONDS);
    try{handler.handle(socket.getInputStream(),socket.getOutputStream());}catch(Exception ignored){}finally{deadline.cancel(false);synchronized(this){peer=null;}}
   }}
  }
 }catch(Exception e){if(!closed)pause();}finally{synchronized(this){server=null;peer=null;}}}}
 private void pause(){try{Thread.sleep(3000);}catch(InterruptedException e){Thread.currentThread().interrupt();close();}}
 private static void quiet(Closeable c){if(c!=null)try{c.close();}catch(IOException ignored){}}
 public synchronized void close(){closed=true;quiet(peer);quiet(server);timer.shutdownNow();}
}
