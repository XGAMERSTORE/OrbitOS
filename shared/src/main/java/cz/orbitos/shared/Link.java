package cz.orbitos.shared;
import java.util.UUID;
/** Transport settings shared by the phone and watch. */
public final class Link {
 public static final UUID SERVICE = UUID.fromString("de2ac708-b7a1-4fc7-b583-5941cba06e13");
 public static boolean validKey(String key){return key!=null && key.matches("[0-9a-f]{48}");}
 public static boolean validAddress(String value){return value!=null && value.matches("(?i)([0-9a-f]{2}:){5}[0-9a-f]{2}");}
 private Link(){}
}
