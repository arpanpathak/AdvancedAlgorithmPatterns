impl Solution {
    /// @param graph weighted adjacency matrix
    /// @return      all-pairs shortest distances
    pub fn floyd_warshall(graph: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let n = graph.len();
        let inf = 1_000_000_000;
        let mut dist = graph;

        for k in 0..n {
            for i in 0..n {
                for j in 0..n {
                    if dist[i][k] < inf && dist[k][j] < inf {
                        dist[i][j] = dist[i][j].min(dist[i][k] + dist[k][j]);
                    }
                }
            }
        }

        dist
    }
}
