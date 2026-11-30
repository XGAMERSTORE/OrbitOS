package cz.orbitos.phone;
import android.content.*;
import android.content.pm.*;
import android.net.Uri;
import java.io.*;
import java.util.*;
import java.util.zip.*;
final class ApkCheck {
 static String inspect(Context c,Uri uri){File tmp=null;try{
  tmp=File.createTempFile("orbit-check-",".apk",c.getCacheDir());
  try(InputStream in=c.getContentResolver().openInputStream(uri);OutputStream out=new FileOutputStream(tmp)){if(in==null)throw new IOException();byte[] b=new byte[32768];long total=0;int n;while((n=in.read(b))!=-1){total+=n;if(total>100L*1024*1024)throw new IOException("Limit 100 MiB");out.write(b,0,n);}}
  PackageInfo p=c.getPackageManager().getPackageArchiveInfo(tmp.getAbsolutePath(),0);if(p==null||p.applicationInfo==null)return "Soubor není čitelné samostatné APK.";
  TreeSet<String> abis=new TreeSet<>();boolean split=false;
  try(ZipFile zip=new ZipFile(tmp)){Enumeration<? extends ZipEntry> entries=zip.entries();while(entries.hasMoreElements()){String[] parts=entries.nextElement().getName().split("/");if(parts.length>=3&&parts[0].equals("lib")&&parts[parts.length-1].endsWith(".so"))abis.add(parts[1]);}}
  split=p.splitNames!=null&&p.splitNames.length>0;
  int min=p.applicationInfo.minSdkVersion;boolean ok=min<=22&&(abis.isEmpty()||abis.contains("mips"))&&!split;
  return p.packageName+"\nMinimální Android API: "+min+" (hodinky: 22)\nNativní ABI: "+(abis.isEmpty()?"žádné nalezené":abis.toString())+"\n\n"+(ok?"Základní kontrola prošla.":"Nekompatibilní nebo vyžaduje další části.")+"\nNejde o test běhu, podpisu, bezpečnosti ani závislosti na Google Play. Instalace vyžaduje přenesení APK na hodinky.";
 }catch(Exception e){return "APK nelze prověřit: "+(e.getMessage()==null?"neplatný soubor":e.getMessage());}finally{if(tmp!=null)tmp.delete();}}
}
