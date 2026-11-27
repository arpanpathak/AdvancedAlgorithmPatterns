import java.util.*;

public class MinimumNumberOfArrowsToBurstBalloons {
    /**
     * @param points balloon spans [x_start, x_end]
     * @return       minimum arrows to burst all balloons
     */
    public int findMinArrowShots(int[][] points) {
        Arrays.sort(points, Comparator.comparingInt(a -> a[1]));   // sort by end

        int arrows = 1;                              // at least one arrow is required
        int clusterEnd = points[0][1];

        for (int[] p : points) {
            if (clusterEnd < p[0]) {                 // no overlap with the current cluster
                arrows++;
                clusterEnd = p[1];
            }
        }

        return arrows;
    }
}
