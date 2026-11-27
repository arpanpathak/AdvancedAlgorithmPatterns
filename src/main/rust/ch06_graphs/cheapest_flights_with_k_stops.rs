use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param n       number of cities (0..n-1)
    /// @param flights flights[i] = [from, to, price]
    /// @param src     departure city
    /// @param dst     arrival city
    /// @param k       max intermediate stops allowed
    /// @return        cheapest price with at most k stops, or -1
    pub fn find_cheapest_price(n: i32, flights: Vec<Vec<i32>>, src: i32, dst: i32, k: i32) -> i32 {
        let mut graph: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();

        for f in &flights {
            graph.entry(f[0]).or_default().push((f[1], f[2]));
        }

        let mut min_cost = vec![i32::MAX; n as usize];
        // BinaryHeap is a max-heap; Reverse makes it a min-heap on (cost, node, stops)
        let mut pq = BinaryHeap::new();
        pq.push(Reverse((0, src, 0)));
        min_cost[src as usize] = 0;

        while let Some(Reverse((cost, node, stops))) = pq.pop() {
            if stops > k + 1 || cost > min_cost[node as usize] {
                continue;
            }
            min_cost[node as usize] = cost;

            if node == dst {
                return cost;
            }

            if let Some(neighbors) = graph.get(&node) {
                for &(nxt, price) in neighbors {
                    pq.push(Reverse((cost + price, nxt, stops + 1)));
                }
            }
        }
        -1
    }
}
