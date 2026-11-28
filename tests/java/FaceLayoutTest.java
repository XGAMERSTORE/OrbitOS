import cz.orbitos.watch.FaceLayout;
public class FaceLayoutTest {
 public static void main(String[] args) {
  int cases=0;
  for(int n=1;n<=10;n++){float w=FaceLayout.rowKeyWidth(n),x=FaceLayout.rowStart(n);check(x>=20&&x+n*w<=300);check(Math.abs(x+n*w/2-160)<0.01);cases+=2;}
  check(FaceLayout.clampOffset(0,2,3)==0);check(FaceLayout.clampOffset(5,2,9)==3);check(FaceLayout.clampOffset(5,2,-1)==0);cases+=3;
  check(FaceLayout.nextMinute(60000)==60000);check(FaceLayout.nextMinute(59999)==1);check(FaceLayout.nextMinute(12345)==47655);cases+=3;
  System.out.println(cases+" layout/timing checks passed");
 }
 static void check(boolean ok){if(!ok)throw new AssertionError();}
}
