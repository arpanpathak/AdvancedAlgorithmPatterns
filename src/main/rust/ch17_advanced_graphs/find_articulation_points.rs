use std::collections::HashSet;

impl Solution {
    /// @param n           vertex count
    /// @param connections undirected edges
    /// @return            articulation points
    pub fn find_cut_vertices(n: i32, connections: Vec<Vec<i32>>) -> HashSet<i32> {
        let n = n as usize;
        let mut g = vec![Vec::new(); n];

        for e in &connections {
            g[e[0] as usize].push(e[1] as usize);
            g[e[1] as usize].push(e[0] as usize);
        }

        let mut label = vec![-1; n];
        let mut low = vec![0; n];
        let mut time = 0;
        let mut cuts = HashSet::new();

        fn dfs(u: usize, parent: i32, g: &Vec<Vec<usize>>, label: &mut Vec<i32>,
               low: &mut Vec<i32>, time: &mut i32, cuts: &mut HashSet<i32>) {
            label[u] = *time;
            low[u] = *time;
            *time += 1;
            let mut children = 0;

            for &v in &g[u] {
                if v as i32 == parent { continue; }

                if label[v] == -1 {
                    children += 1;
                    dfs(v, u as i32, g, label, low, time, cuts);
                    low[u] = low[u].min(low[v]);

                    if parent == -1 && children >= 2 { cuts.insert(u as i32); }
                    if parent != -1 && low[v] >= label[u] { cuts.insert(u as i32); }
                } else {
                    low[u] = low[u].min(label[v]);   // back edge
                }
            }
        }

        for i in 0..n {
            if label[i] == -1 { dfs(i, -1, &g, &mut label, &mut low, &mut time, &mut cuts); }
        }

        cuts
    }
}
