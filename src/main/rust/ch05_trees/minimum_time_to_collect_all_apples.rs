impl Solution {
    /// @param n         node count
    /// @param edges     tree edges
    /// @param has_apple apple flags
    /// @return          minimum traversal time
    pub fn min_time(n: i32, edges: Vec<Vec<i32>>, has_apple: Vec<bool>) -> i32 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for edge in &edges {
            let (u, v) = (edge[0] as usize, edge[1] as usize);
            graph[u].push(v);
            graph[v].push(u);
        }

        fn dfs(node: usize, parent: Option<usize>, graph: &[Vec<usize>], has_apple: &[bool]) -> i32 {
            let mut total = 0;

            for &child in &graph[node] {
                if Some(child) == parent {
                    continue;
                }

                let child_time = dfs(child, Some(node), graph, has_apple);
                if child_time > 0 || has_apple[child] {
                    total += child_time + 2;
                }
            }

            total
        }

        dfs(0, None, &graph, &has_apple)
    }
}
