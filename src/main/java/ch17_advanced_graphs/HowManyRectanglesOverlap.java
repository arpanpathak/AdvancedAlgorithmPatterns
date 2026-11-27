import java.util.*;

class CountOverlappingPairs {
    record Rect(int bx, int by, int tx, int ty) {}

    private boolean yOverlap(Rect a, Rect b) {
        return !(a.ty() <= b.by() || a.by() >= b.ty());
    }

    /**
     * @param rectangles axis-aligned rects [bottomX, bottomY, topX, topY]
     * @return           number of positive-area overlapping pairs
     */
    public int countOverlappingPairs(int[][] rectangles) {
        List<int[]> events = new ArrayList<>();   // {x, type, bx, by, tx, ty}

        for (int[] r : rectangles) {
            events.add(new int[]{r[0], 1, r[0], r[1], r[2], r[3]});   // START
            events.add(new int[]{r[2], -1, r[0], r[1], r[2], r[3]});  // END
        }
        events.sort((a, b) -> a[0] != b[0] ? a[0] - b[0] : b[1] - a[1]);

        TreeSet<int[]> active = new TreeSet<>((a, b) -> a[1] != b[1] ? a[1] - b[1]
                : (a[3] != b[3] ? a[3] - b[3] : a[2] - b[2]));
        int count = 0;

        for (int[] e : events) {
            if (e[1] == 1) {   // START
                Rect cur = new Rect(e[2], e[3], e[4], e[5]);

                for (int[] a : active.headSet(new int[]{0, cur.ty(), 0, 0, 0, 0}, false)) {
                    Rect ar = new Rect(a[2], a[3], a[4], a[5]);
                    if (ar.ty() > cur.by() && yOverlap(cur, ar)) count++;
                }
                active.add(e);
            } else {           // END
                active.remove(e);
            }
        }

        return count;
    }
}
