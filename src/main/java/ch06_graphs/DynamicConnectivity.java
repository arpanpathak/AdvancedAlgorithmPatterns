class DynamicConnectivity {
    static class DSU {
        int[] parent, size;
        int components;
        DSU(int n) { parent = new int[n]; size = new int[n];
                     for (int i = 0; i < n; i++) parent[i] = i;
                     java.util.Arrays.fill(size, 1); components = n; }
        int find(int i) { return parent[i] == i ? i : (parent[i] = find(parent[i])); }
        boolean union(int i, int j) {
            int ri = find(i), rj = find(j);
            if (ri == rj) return false;
            if (size[ri] < size[rj]) { int t = ri; ri = rj; rj = t; }
            parent[rj] = ri; size[ri] += size[rj]; components--;
            return true;
        }
    }

    /**
     * @param n        number of nodes
     * @param allEdges every edge that ever exists
     * @param removals edges removed in chronological order
     * @return         component count before each removal
     */
    public int[] solve(int n, int[][] allEdges, int[][] removals) {
        DSU dsu = new DSU(n);
        java.util.Set<String> removed = new java.util.HashSet<>();

        for (int[] e : removals) removed.add(e[0] + "," + e[1]);

        for (int[] e : allEdges) {
            if (!removed.contains(e[0] + "," + e[1])
                    && !removed.contains(e[1] + "," + e[0])) dsu.union(e[0], e[1]);
        }

        int[] result = new int[removals.length];

        for (int i = removals.length - 1; i >= 0; i--) {
            result[i] = dsu.components;
            dsu.union(removals[i][0], removals[i][1]);
        }

        return result;
    }
}
