impl Solution {
    /// @param parent parent array (-1 = root)
    /// @param s      node characters
    /// @return       longest path with differing adjacent chars
    pub fn longest_path(parent: Vec<i32>, s: String) -> i32 {
        let n = parent.len();
        let mut children = vec![Vec::new(); n];

        for i in 1..n { children[parent[i] as usize].push(i); }

        let bytes: Vec<char> = s.chars().collect();
        let mut best = 1;

        fn dfs(node: usize, children: &Vec<Vec<usize>>, s: &Vec<char>, best: &mut i32) -> i32 {
            let mut max_depth = 1;

            for &child in &children[node] {
                let child_depth = dfs(child, children, s, best);

                if s[child] != s[node] {
                    *best = (*best).max(max_depth + child_depth);
                    max_depth = max_depth.max(child_depth + 1);
                }
            }

            max_depth
        }

        dfs(0, &children, &bytes, &mut best);
        best
    }
}
