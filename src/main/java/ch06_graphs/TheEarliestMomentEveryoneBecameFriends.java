import java.util.*;

public class TheEarliestMomentEveryoneBecameFriends {
    private static class DisjointSet {
        int[] parent, rank;
        int components;

        DisjointSet(int n) {
            parent = new int[n];
            rank = new int[n];
            components = n;

            for (int i = 0; i < n; i++) parent[i] = i;
        }

        int find(int x) {
            if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
            return parent[x];
        }

        void union(int x, int y) {
            int rx = find(x), ry = find(y);
            if (rx == ry) return;                              // no merge
            if (rank[rx] > rank[ry]) parent[ry] = rx;
            else if (rank[rx] < rank[ry]) parent[rx] = ry;
            else { parent[ry] = rx; rank[rx]++; }              // tie
            components--;
        }
    }

    /**
     * @param logs [timestamp, x, y] friendship events
     * @param n    number of people
     * @return     earliest time everyone is connected, or -1
     */
    public int earliestAcq(int[][] logs, int n) {
        Arrays.sort(logs, Comparator.comparingInt(a -> a[0]));  // time order
        DisjointSet ds = new DisjointSet(n);

        for (int[] log : logs) {
            ds.union(log[1], log[2]);
            if (ds.components == 1) return log[0];              // everyone connected
        }

        return -1;
    }
}
