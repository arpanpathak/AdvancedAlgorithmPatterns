impl Solution {
    /// @param n           number of servers
    /// @param connections undirected edges
    /// @return            all bridges (critical connections)
    pub fn critical_connections(n: i32, connections: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for c in &connections {
            graph[c[0] as usize].push(c[1] as usize);
            graph[c[1] as usize].push(c[0] as usize);
        }

        let (mut label, mut low) = (vec![0usize; n], vec![0usize; n]);
        let mut visited = vec![false; n];
        let mut depth = 0usize;
        let mut result: Vec<Vec<i32>> = Vec::new();

        fn dfs(node: usize, parent: usize, graph: &Vec<Vec<usize>>, label: &mut Vec<usize>,
               low: &mut Vec<usize>, visited: &mut Vec<bool>, depth: &mut usize,
               result: &mut Vec<Vec<i32>>) {
            visited[node] = true;
            label[node] = *depth;
            low[node] = *depth;
            *depth += 1;

            for &nxt in &graph[node] {
                if nxt == parent { continue; }

                if !visited[nxt] {
                    dfs(nxt, node, graph, label, low, visited, depth, result);

                    if label[node] < low[nxt] {        // subtree can't reach above: bridge
                        result.push(vec![node as i32, nxt as i32]);
                    }
                    low[node] = low[node].min(low[nxt]);
                } else {
                    low[node] = low[node].min(label[nxt]);   // back edge reach
                }
            }
        }

        dfs(0, usize::MAX, &graph, &mut label, &mut low, &mut visited, &mut depth, &mut result);
        result
    }
}
