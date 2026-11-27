use std::collections::HashMap;

impl Solution {
    /// @param edges functional graph edges
    /// @return      longest cycle length, or -1
    pub fn longest_cycle(edges: Vec<i32>) -> i32 {
        let n = edges.len();
        let mut color = vec![0u8; n];        // 0, 1, 2
        let mut dist: HashMap<usize, i32> = HashMap::new();
        let mut best = -1;

        fn dfs(node: usize, d: i32, edges: &Vec<i32>, color: &mut Vec<u8>,
               dist: &mut HashMap<usize, i32>, best: &mut i32) {
            if color[node] == 2 { return; }
            if color[node] == 1 {
                *best = (*best).max(d - dist[&node]);
                return;
            }

            color[node] = 1;
            dist.insert(node, d);
            if edges[node] != -1 {
                dfs(edges[node] as usize, d + 1, edges, color, dist, best);
            }
            color[node] = 2;
        }

        for i in 0..n {
            if color[i] == 0 { dfs(i, 0, &edges, &mut color, &mut dist, &mut best); }
        }

        best
    }
}
