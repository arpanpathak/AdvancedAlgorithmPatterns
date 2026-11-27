impl Solution {
    /// @param n     number of vertices (0..n-1)
    /// @param edges directed edges (from, to)
    /// @return      the strongly connected components
    pub fn strongly_connected_components(n: usize, edges: &[(usize, usize)]) -> Vec<Vec<usize>> {
        let mut adj = vec![Vec::new(); n];
        let mut rev_adj = vec![Vec::new(); n];

        for &(u, v) in edges {
            adj[u].push(v);
            rev_adj[v].push(u);             // transpose, built up front
        }

        let mut visited = vec![false; n];
        let mut finish_order = Vec::new();

        fn fill_order(
            v: usize, adj: &Vec<Vec<usize>>, visited: &mut Vec<bool>, order: &mut Vec<usize>,
        ) {
            visited[v] = true;

            for &nxt in &adj[v] {
                if !visited[nxt] {
                    fill_order(nxt, adj, visited, order);
                }
            }
            order.push(v);                  // finished -> record
        }

        for v in 0..n {
            if !visited[v] {
                fill_order(v, &adj, &mut visited, &mut finish_order);
            }
        }

        visited.fill(false);
        let mut components = Vec::new();

        fn dfs_transposed(
            v: usize, rev_adj: &Vec<Vec<usize>>, visited: &mut Vec<bool>, comp: &mut Vec<usize>,
        ) {
            visited[v] = true;
            comp.push(v);

            for &nxt in &rev_adj[v] {
                if !visited[nxt] {
                    dfs_transposed(nxt, rev_adj, visited, comp);
                }
            }
        }

        for &v in finish_order.iter().rev() {   // last finished first
            if !visited[v] {
                let mut comp = Vec::new();
                dfs_transposed(v, &rev_adj, &mut visited, &mut comp);
                components.push(comp);
            }
        }

        components
    }
}
