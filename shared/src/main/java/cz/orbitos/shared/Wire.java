package cz.orbitos.shared;
import java.io.*;import java.net.*;import java.nio.charset.StandardCharsets;import org.json.JSONObject;
public final class Wire {
 public static final int PORT=42871;
 public static void send(DataOutputStream out,String key,JSONObject j,boolean response)throws Exception{Frame.send(out,key,j.toString().getBytes(StandardCharsets.UTF_8),response);}
 public static JSONObject receive(DataInputStream in,String key,boolean response)throws Exception{return new JSONObject(new String(Frame.receive(in,key,response),StandardCharsets.UTF_8));}
 public static JSONObject request(String host,String key,JSONObject req)throws Exception{if(!Link.validKey(key))throw new IOException("Invalid pairing key");try(Socket s=new Socket()){s.connect(new InetSocketAddress(host,PORT),2000);s.setSoTimeout(3000);return exchange(s.getInputStream(),s.getOutputStream(),key,req);}}
 public static JSONObject exchange(InputStream in,OutputStream out,String key,JSONObject req)throws Exception{send(new DataOutputStream(out),key,req,false);JSONObject r=receive(new DataInputStream(in),key,true);if(!req.getString("id").equals(r.optString("id")))throw new IOException("Response mismatch");return r;}
}
