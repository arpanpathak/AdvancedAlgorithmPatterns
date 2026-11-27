import java.util.*;

public class CountRectangles {
    /**
     * @param points list of (x, y)
     * @return       number of axis-aligned rectangles
     */
    public int countRectangles(int[][] points) {
        Set<String> set = new HashSet<>();

        for (int[] p : points) set.add(p[0] + "," + p[1]);

        int count = 0;

        for (int i = 0; i < points.length; i++) {
            for (int j = i + 1; j < points.length; j++) {
                int x1 = points[i][0], y1 = points[i][1];
                int x2 = points[j][0], y2 = points[j][1];

                if (x1 == x2 || y1 == y2) continue;   // not a diagonal

                if (set.contains(x1 + "," + y2) && set.contains(x2 + "," + y1)) {
                    count++;                           // the other two corners exist
                }
            }
        }

        return count / 2;                              // each rectangle counted twice
    }
}
