use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashSet};

impl Solution {
    /// @param points points[i] = [x, y]
    /// @return       minimum cost to connect all points
    pub fn min_cost_connect_points(points: Vec<Vec<i32>>) -> i32 {
        let n = points.len();
        let mut remaining: HashSet<usize> = (0..n).collect();
        let mut pq: BinaryHeap<Reverse<(i32, usize)>> = BinaryHeap::new();
        pq.push(Reverse((0, 0)));            // seed the tree at point 0
        let mut total = 0;

        while !remaining.is_empty() {
            let Reverse((weight, dest)) = pq.pop().unwrap();
            if !remaining.remove(&dest) { continue; }   // stale entry
            total += weight;                 // cheapest crossing edge: take it

            for &other in &remaining {
                let d = (points[dest][0] - points[other][0]).abs()
                      + (points[dest][1] - points[other][1]).abs();
                pq.push(Reverse((d, other)));    // extend the frontier
            }
        }

        total
    }
}
