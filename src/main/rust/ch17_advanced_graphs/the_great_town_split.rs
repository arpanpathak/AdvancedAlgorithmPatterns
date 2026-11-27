impl Solution {
    /// @param n     region count
    /// @param edges tree edges (0-based)
    /// @param pops  region populations
    /// @return      minimum population difference after one cut
    pub fn min_difference(n: i32, edges: Vec<Vec<i32>>, pops: Vec<i64>) -> i64 {
        let n = n as usize;
        let mut children = vec![Vec::new(); n];

        for e in &edges {
            children[e[0] as usize].push(e[1] as usize);
            children[e[1] as usize].push(e[0] as usize);
        }

        let total: i64 = pops.iter().sum();
        let mut min_diff = i64::MAX;

        fn dfs(node: usize, parent: i64, children: &Vec<Vec<usize>>, pops: &Vec<i64>,
               total: i64, min_diff: &mut i64) -> i64 {
            let mut sum = pops[node];

            for &child in &children[node] {
                if child as i64 != parent {
                    sum += dfs(child, node as i64, children, pops, total, min_diff);
                }
            }

            if parent != -1 {
                *min_diff = (*min_diff).min((total - 2 * sum).abs());
            }

            sum
        }

        dfs(0, -1, &children, &pops, total, &mut min_diff);
        min_diff
    }
}
