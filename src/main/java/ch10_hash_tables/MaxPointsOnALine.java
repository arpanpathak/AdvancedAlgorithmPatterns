import java.util.*;

public class MaxPointsOnALine {
    /**
     * @param points point coordinates
     * @return       max points on a single line
     */
    public int maxPoints(int[][] points) {
        if (points.length <= 2) return points.length;

        int best = 1;

        for (int i = 0; i < points.length; i++) {
            int same = 1;
            Map<Double, Integer> slopes = new HashMap<>();

            for (int j = i + 1; j < points.length; j++) {
                int dx = points[j][0] - points[i][0];
                int dy = points[j][1] - points[i][1];

                if (dx == 0 && dy == 0) { same++; best = Math.max(best, same); continue; }

                double slope;
                if (dx == 0) slope = Double.POSITIVE_INFINITY;
                else if (dy == 0) slope = 0.0;
                else slope = (double) dy / dx;

                slopes.put(slope, slopes.getOrDefault(slope, 0) + 1);
                best = Math.max(best, slopes.get(slope) + same);
            }
        }

        return best;
    }
}
