import java.util.*;

public class RectangleAreaII {
    /**
     * @param rectangles [x1, y1, x2, y2] list
     * @return          union area mod 1e9+7
     */
    public int rectangleArea(int[][] rectangles) {
        long MOD = 1_000_000_007L;

        List<Integer> xs = new ArrayList<>();

        for (int[] r : rectangles) { xs.add(r[0]); xs.add(r[2]); }
        Collections.sort(xs);

        long total = 0;

        for (int i = 0; i < xs.size() - 1; i++) {
            int x1 = xs.get(i), x2 = xs.get(i + 1);
            if (x1 == x2) continue;

            List<int[]> ys = new ArrayList<>();

            for (int[] r : rectangles) {
                if (r[0] <= x1 && x2 <= r[2]) ys.add(new int[]{r[1], r[3]});
            }
            if (ys.isEmpty()) continue;

            ys.sort((a, b) -> a[0] - b[0]);
            long height = 0, bottom = -1, top = -1;

            for (int[] y : ys) {
                if (y[0] > top) {
                    height += top - bottom;
                    bottom = y[0];
                    top = y[1];
                } else {
                    top = Math.max(top, y[1]);
                }
            }
            height += top - bottom;

            total = (total + (long) (x2 - x1) * height) % MOD;
        }

        return (int) total;
    }
}
