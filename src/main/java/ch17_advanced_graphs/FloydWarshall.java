public class FloydWarshall {
    /**
     * @param graph weighted adjacency matrix
     * @return      all-pairs shortest distances
     */
    public int[][] floydWarshall(int[][] graph) {
        int n = graph.length;
        int INF = 1_000_000_000;
        int[][] dist = new int[n][n];

        for (int i = 0; i < n; i++) System.arraycopy(graph[i], 0, dist[i], 0, n);

        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (dist[i][k] < INF && dist[k][j] < INF)
                        dist[i][j] = Math.min(dist[i][j], dist[i][k] + dist[k][j]);
        return dist;
    }
}
