public class FindRedundantConnection {
    private int[] parent;

    private int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    private boolean union(int x, int y) {
        int rootX = find(x), rootY = find(y);
        if (rootX == rootY) return false;        // already connected: cycle
        parent[rootY] = rootX;
        return true;
    }

    /**
     * @param edges tree + one extra edge
     * @return      the redundant edge
     */
    public int[] findRedundantConnection(int[][] edges) {
        parent = new int[1001];

        for (int i = 0; i < parent.length; i++) parent[i] = i;

        for (int[] e : edges) {
            if (!union(e[0], e[1])) return e;   // the redundant edge
        }

        return new int[0];
    }
}
