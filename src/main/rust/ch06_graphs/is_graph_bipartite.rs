use std::collections::VecDeque;

impl Solution {
    /// @param graph adjacency list of an undirected graph
    /// @return      true iff the graph can be split into two independent sets
    pub fn is_bipartite(graph: Vec<Vec<i32>>) -> bool {
        let mut color = vec![0i32; graph.len()];    // 0 = unseen, 1/-1 = sides

        for start in 0..graph.len() {
            if color[start] != 0 {
                continue;                           // component already colored
            }
            color[start] = 1;

            let mut queue = VecDeque::new();
            queue.push_back(start);

            while let Some(cur) = queue.pop_front() {
                for &next in &graph[cur] {
                    let n = next as usize;
                    if color[n] == color[cur] {
                        return false;               // CONFLICT
                    }
                    if color[n] == 0 {
                        color[n] = -color[cur];     // paint the other side
                        queue.push_back(n);
                    }
                }
            }
        }

        true
    }
}
