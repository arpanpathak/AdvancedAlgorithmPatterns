impl Solution {
    /// @param n     vertex count
    /// @param paths undirected edges (1-based)
    /// @return      a valid 4-coloring
    pub fn garden_no_adj(n: i32, paths: Vec<Vec<i32>>) -> Vec<i32> {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for p in &paths {
            graph[p[0] as usize - 1].push(p[1] as usize - 1);
            graph[p[1] as usize - 1].push(p[0] as usize - 1);
        }

        let mut colors = vec![0; n];

        for i in 0..n {
            let mut used = [false; 5];

            for &nb in &graph[i] {
                if colors[nb] != 0 { used[colors[nb] as usize] = true; }
            }

            for c in 1..=4 {
                if !used[c as usize] { colors[i] = c; break; }
            }
        }

        colors
    }
}
