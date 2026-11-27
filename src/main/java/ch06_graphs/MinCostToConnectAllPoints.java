import java.util.*;

public class MinCostToConnectAllPoints {
    private int[] parent, rank;

    /**
     * @param points points[i] = [x, y] coordinates
     * @return       minimum total Manhattan distance to connect all points
     */
    public int minCostConnectPoints(int[][] points) {
        int n = points.length;
        List<int[]> edges = new ArrayList<>();          // {weight, i, j}

        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                int w = Math.abs(points[i][0] - points[j][0]) + Math.abs(points[i][1] - points[j][1]);
                edges.add(new int[]{w, i, j});
            }
        }
        edges.sort(Comparator.comparingInt(e -> e[0]));

        parent = new int[n];
        rank = new int[n];

        for (int i = 0; i < n; i++) parent[i] = i;

        int cost = 0, taken = 0;

        for (int[] e : edges) {
            if (union(e[1], e[2])) {                    // returns false if already connected
                cost += e[0];
                if (++taken == n - 1) break;            // MST has exactly n-1 edges
            }
        }

        return cost;
    }

    private int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    private boolean union(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return false;
        if (rank[rx] < rank[ry]) parent[rx] = ry;          // union by rank
        else if (rank[rx] > rank[ry]) parent[ry] = rx;
        else { parent[ry] = rx; rank[rx]++; }
        return true;
    }
}
