package cz.orbitos.phone;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import java.util.UUID;

/** A draft, never an automatic send. Number is configured locally on the phone. */
final class NewChat {
 static final String CHANNEL="orbit_drafts";
 static final int NOTICE=431;
 static boolean validNumber(String s){return s!=null&&s.matches("[1-9][0-9]{6,14}");}
 static void channel(Context c){if(Build.VERSION.SDK_INT>=26){NotificationChannel n=new NotificationChannel(CHANNEL,"Orbit – nové zprávy",NotificationManager.IMPORTANCE_DEFAULT);n.setLockscreenVisibility(Notification.VISIBILITY_SECRET);c.getSystemService(NotificationManager.class).createNotificationChannel(n);}}
 static void cancel(Context c){c.getSystemService(NotificationManager.class).cancel(NOTICE);}
 static void prepare(Context c,String number,String message,String id)throws Exception{
  if(!validNumber(number))throw new Exception("Nastav číslo kontaktu v telefonu");
  if(Build.VERSION.SDK_INT>=33&&c.checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=PackageManager.PERMISSION_GRANTED)throw new Exception("Povol oznámení Orbit Bridge");
  NotificationManager nm=c.getSystemService(NotificationManager.class);channel(c);
  if(!nm.areNotificationsEnabled()||(Build.VERSION.SDK_INT>=26&&nm.getNotificationChannel(CHANNEL).getImportance()==NotificationManager.IMPORTANCE_NONE))throw new Exception("Oznámení Orbit Bridge jsou vypnutá");
  Uri uri=new Uri.Builder().scheme("https").authority("wa.me").appendPath(number).appendQueryParameter("text",message).build();
  Intent open=new Intent(Intent.ACTION_VIEW,uri).setPackage("com.whatsapp").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
  if(open.resolveActivity(c.getPackageManager())==null)throw new Exception("WhatsApp nelze otevřít");
  PendingIntent pi=PendingIntent.getActivity(c,UUID.fromString(id).hashCode(),open,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_ONE_SHOT);
  Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(c,CHANNEL):new Notification.Builder(c);
  nm.notify(NOTICE,b.setSmallIcon(android.R.drawable.ic_dialog_email).setContentTitle("Orbit: připravená zpráva").setContentText("Otevři WhatsApp a potvrď odeslání").setContentIntent(pi).setVisibility(Notification.VISIBILITY_SECRET).setAutoCancel(true).build());
 }
}
