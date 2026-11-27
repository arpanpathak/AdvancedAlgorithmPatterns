use std::collections::VecDeque;

impl Solution {
    /// @param graph adjacency list
    /// @return      shortest path length visiting every node
    pub fn shortest_path_length(graph: Vec<Vec<i32>>) -> i32 {
        let n = graph.len();
        let target = (1usize << n) - 1;
        let mut visited = vec![vec![false; target + 1]; n];
        let mut q: VecDeque<(usize, usize, i32)> = VecDeque::new();

        for i in 0..n {                      // every node can start the walk
            q.push_back((i, 1usize << i, 0));
            visited[i][1usize << i] = true;
        }

        while let Some((node, mask, steps)) = q.pop_front() {
            if mask == target { return steps; }   // visited everything: done

            for &nxt in &graph[node] {
                let nxt = nxt as usize;
                let new_mask = mask | (1usize << nxt);
                if !visited[nxt][new_mask] {
                    visited[nxt][new_mask] = true;
                    q.push_back((nxt, new_mask, steps + 1));
                }
            }
        }
        -1
    }
}
