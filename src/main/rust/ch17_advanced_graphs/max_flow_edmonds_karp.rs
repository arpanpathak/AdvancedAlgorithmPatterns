use std::collections::VecDeque;

impl Solution {
    /// @param graph  capacity matrix (directed)
    /// @param source source node
    /// @param sink   sink node
    /// @return       maximum flow
    pub fn max_flow(graph: Vec<Vec<i32>>, source: usize, sink: usize) -> i32 {
        let n = graph.len();
        let mut residual = graph.clone();   // capacities still available (forward + undo)
        let mut flow = 0;

        loop {
            let mut parent = vec![usize::MAX; n];
            parent[source] = source;
            let mut q = VecDeque::from([source]);

            while let Some(u) = q.pop_front() {
                for v in 0..n {
                    if parent[v] == usize::MAX && residual[u][v] > 0 {
                        parent[v] = u;
                        q.push_back(v);
                    }
                }
            }
            if parent[sink] == usize::MAX { break; }   // no augmenting path

            let mut bottleneck = i32::MAX;             // min capacity along the path
            let mut v = sink;

            while v != source {
                bottleneck = bottleneck.min(residual[parent[v]][v]);
                v = parent[v];
            }

            let mut v = sink;

            while v != source {
                let u = parent[v];
                residual[u][v] -= bottleneck;          // forward: consume
                residual[v][u] += bottleneck;          // reverse: undo capacity
                v = u;
            }
            flow += bottleneck;
        }

        flow
    }
}
