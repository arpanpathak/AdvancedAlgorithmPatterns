impl Solution {
    /// @param points points[i] = [x, y] coordinates
    /// @return       minimum total Manhattan distance to connect all points
    pub fn min_cost_connect_points(points: Vec<Vec<i32>>) -> i32 {
        let n = points.len();
        let mut edges = Vec::new();

        for i in 0..n {
            for j in (i + 1)..n {
                let w = (points[i][0] - points[j][0]).abs() + (points[i][1] - points[j][1]).abs();
                edges.push((w, i, j));
            }
        }
        edges.sort_unstable();

        let mut parent: Vec<usize> = (0..n).collect();
        let mut rank = vec![0u32; n];

        fn find(parent: &mut Vec<usize>, x: usize) -> usize {
            if parent[x] != x {
                parent[x] = find(parent, parent[x]);      // path compression
            }
            parent[x]
        }

        let mut cost = 0;
        let mut taken = 0;

        for (w, i, j) in edges {
            let (ri, rj) = (find(&mut parent, i), find(&mut parent, j));
            if ri != rj {
                if rank[ri] < rank[rj] {                  // union by rank
                    parent[ri] = rj;
                } else if rank[ri] > rank[rj] {
                    parent[rj] = ri;
                } else {
                    parent[rj] = ri;
                    rank[ri] += 1;
                }
                cost += w;
                taken += 1;
                if taken == n - 1 {
                    break;                                // MST has exactly n-1 edges
                }
            }
        }

        cost
    }
}
