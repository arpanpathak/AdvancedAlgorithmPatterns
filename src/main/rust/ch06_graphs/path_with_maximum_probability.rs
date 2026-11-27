use std::collections::BinaryHeap;
use std::cmp::Ordering;

#[derive(PartialEq)]
struct State { p: f64, node: usize }
impl Eq for State {}
impl PartialOrd for State { fn partial_cmp(&self, o: &Self) -> Option<Ordering> { self.p.partial_cmp(&o.p) } }
impl Ord for State { fn cmp(&self, o: &Self) -> Ordering { self.p.partial_cmp(&o.p).unwrap() } }

impl Solution {
    /// @param n          node count
    /// @param edges      undirected edges
    /// @param succ_prob  edge probabilities
    /// @param start_node start
    /// @param end_node   end
    /// @return           max path probability
    pub fn max_probability(n: i32, edges: Vec<Vec<i32>>, succ_prob: Vec<f64>,
                           start_node: i32, end_node: i32) -> f64 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for (i, e) in edges.iter().enumerate() {
            graph[e[0] as usize].push((e[1] as usize, succ_prob[i]));
            graph[e[1] as usize].push((e[0] as usize, succ_prob[i]));
        }

        let mut probs = vec![0.0; n];
        let mut pq: BinaryHeap<State> = BinaryHeap::new();
        probs[start_node as usize] = 1.0;
        pq.push(State { p: 1.0, node: start_node as usize });

        while let Some(cur) = pq.pop() {
            if cur.node == end_node as usize { return cur.p; }

            for &(nxt, ep) in &graph[cur.node] {
                let np = cur.p * ep;
                if np > probs[nxt] {
                    probs[nxt] = np;
                    pq.push(State { p: np, node: nxt });
                }
            }
        }
        0.0
    }
}
