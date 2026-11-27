impl Solution {
    /// @param values   node values
    /// @param edges    undirected weighted edges
    /// @param max_time budget
    /// @return         max collected quality
    pub fn maximal_path_quality(values: Vec<i32>, edges: Vec<Vec<i32>>, max_time: i32) -> i32 {
        let n = values.len();
        let mut graph = vec![Vec::new(); n];

        for e in &edges {
            graph[e[0] as usize].push((e[1] as usize, e[2]));
            graph[e[1] as usize].push((e[0] as usize, e[2]));
        }

        let mut best = 0;
        let mut visited = vec![false; n];
        visited[0] = true;

        fn dfs(node: usize, time: i32, quality: i32, values: &Vec<i32>,
               graph: &Vec<Vec<(usize, i32)>>, visited: &mut Vec<bool>, max_time: i32,
               best: &mut i32) {
            if time > max_time { return; }
            if node == 0 { *best = (*best).max(quality); }

            for &(nxt, t) in &graph[node] {
                let nt = time + t;
                if nt > max_time { continue; }

                if !visited[nxt] {
                    visited[nxt] = true;
                    dfs(nxt, nt, quality + values[nxt], values, graph, visited, max_time, best);
                    visited[nxt] = false;
                } else {
                    dfs(nxt, nt, quality, values, graph, visited, max_time, best);
                }
            }
        }

        dfs(0, 0, values[0], &values, &graph, &mut visited, max_time, &mut best);
        best
    }
}
