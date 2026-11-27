import java.util.*;

public class KClosestPointsToOrigin {
    /**
     * @param points points[i] = [x, y]
     * @param k      how many closest to return
     * @return       the k closest points to the origin (any order)
     */
    public int[][] kClosest(int[][] points, int k) {
        int start = 0, end = points.length - 1;

        while (start < end) {
            int pivotIndex = partition(points, start, end);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return Arrays.copyOf(points, k);                         // the k closest
    }

    private int partition(int[][] points, int start, int end) {
        int pivotIdx = start + new Random().nextInt(end - start + 1);
        swap(points, pivotIdx, end);                             // random pivot to the end
        int pivotDist = dist(points[end]);

        int i = start;

        for (int j = start; j < end; j++) {
            if (dist(points[j]) <= pivotDist) swap(points, i++, j);
        }
        swap(points, i, end);
        return i;
    }

    private int dist(int[] p) { return p[0] * p[0] + p[1] * p[1]; }   // squared: no sqrt

    private void swap(int[][] a, int i, int j) {
        int[] t = a[i]; a[i] = a[j]; a[j] = t;
    }
}
