use std::collections::BinaryHeap;
use std::cmp::Reverse;

impl Solution {
    /// @param n     house count
    /// @param wells well costs
    /// @param pipes pipe edges
    /// @return      min water cost
    pub fn min_cost_to_supply_water(n: i32, wells: Vec<i32>, pipes: Vec<Vec<i32>>) -> i32 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n + 1];

        for (i, &cost) in wells.iter().enumerate() {
            graph[0].push((i + 1, cost));
        }

        for p in &pipes {
            graph[p[0] as usize].push((p[1] as usize, p[2]));
            graph[p[1] as usize].push((p[0] as usize, p[2]));
        }

        let mut pq: BinaryHeap<Reverse<(i32, usize)>> = BinaryHeap::new();
        let mut visited = vec![false; n + 1];
        pq.push(Reverse((0, 0)));

        let mut total = 0;

        while let Some(Reverse((cost, node))) = pq.pop() {
            if visited[node] { continue; }

            visited[node] = true;
            total += cost;

            for &(nxt, c) in &graph[node] {
                if !visited[nxt] { pq.push(Reverse((c, nxt))); }
            }
        }

        total
    }
}
