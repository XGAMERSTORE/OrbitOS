package cz.orbitos.watch;
/** Layout coordinates on the 320x300 Pace viewport. No Android dependencies. */
public final class FaceLayout {
    private FaceLayout() {}
    public static float rowKeyWidth(int count) {
        if (count < 1 || count > 10) throw new IllegalArgumentException("key count");
        return Math.min(46f, 280f / count);
    }
    public static float rowStart(int count) { return 160f - rowKeyWidth(count) * count / 2f; }
    public static int clampOffset(int size, int visible, int value) {
        return Math.max(0, Math.min(Math.max(0, size-visible), value));
    }
    public static long nextMinute(long now) { return 60000L - ((now % 60000L + 60000L) % 60000L); }
}
