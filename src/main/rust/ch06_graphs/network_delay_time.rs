use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param times directed [u, v, weight] edges
    /// @param n     node count (1-indexed)
    /// @param k     source node
    /// @return      time for all nodes to receive the signal, or -1
    pub fn network_delay_time(times: Vec<Vec<i32>>, n: i32, k: i32) -> i32 {
        let mut adj: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();

        for t in &times { adj.entry(t[0]).or_default().push((t[1], t[2])); }

        let mut dist: HashMap<i32, i32> = (1..=n).map(|i| (i, i32::MAX)).collect();
        dist.insert(k, 0);
        let mut pq = BinaryHeap::new();
        pq.push((Reverse(0), k));

        let (mut visited, mut max_delay) = (0, 0);

        while let Some((Reverse(time), u)) = pq.pop() {
            if time > dist[&u] { continue; }        // stale entry

            visited += 1;
            max_delay = max_delay.max(time);

            if let Some(edges) = adj.get(&u) {
                for &(v, w) in edges {
                    if dist[&u] + w < dist[&v] {    // relaxation
                        dist.insert(v, dist[&u] + w);
                        pq.push((Reverse(dist[&u] + w), v));
                    }
                }
            }
        }
        if visited == n { max_delay } else { -1 }
    }
}
