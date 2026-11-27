impl Solution {
    /// @param n           number of cities
    /// @param connections directed roads [from, to]
    /// @return            minimum roads to reverse so every city reaches 0
    pub fn min_reorder(n: i32, connections: Vec<Vec<i32>>) -> i32 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];          // (from, to) per endpoint

        for e in &connections {
            let (a, b) = (e[0] as usize, e[1] as usize);
            graph[a].push((a, b));                   // forward endpoint
            graph[b].push((a, b));                   // backward endpoint
        }

        let mut visited = vec![false; n];
        let mut changes = 0;

        fn dfs(city: usize, graph: &Vec<Vec<(usize, usize)>>, visited: &mut Vec<bool>, changes: &mut i32) {
            visited[city] = true;

            for &(frm, to) in &graph[city] {
                let neighbor = if frm == city { to } else { frm };
                if !visited[neighbor] {
                    if frm == city { *changes += 1; }   // edge points away from 0: must flip
                    dfs(neighbor, graph, visited, changes);
                }
            }
        }

        dfs(0, &graph, &mut visited, &mut changes);
        changes
    }
}
