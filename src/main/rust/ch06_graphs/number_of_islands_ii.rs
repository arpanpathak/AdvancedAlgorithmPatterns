impl Solution {
    /// @param m         rows
    /// @param n         cols
    /// @param positions placements in order
    /// @return          island count after each placement
    pub fn num_islands2(m: i32, n: i32, positions: Vec<Vec<i32>>) -> Vec<i32> {
        let (m, n) = (m as usize, n as usize);
        let mut parent = vec![-1i32; m * n];
        let mut result = Vec::new();
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let mut count = 0i32;

        fn find(parent: &mut Vec<i32>, mut i: usize) -> usize {
            while parent[i] as usize != i {
                parent[i] = parent[parent[i] as usize];
                i = parent[i] as usize;
            }

            i
        }

        for p in positions {
            let (r, c) = (p[0] as usize, p[1] as usize);
            let id = r * n + c;
            if parent[id] != -1 { result.push(count); continue; }

            parent[id] = id as i32;
            count += 1;

            for (dr, dc) in dirs {
                let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                if nr >= 0 && nc >= 0 && (nr as usize) < m && (nc as usize) < n {
                    let nid = nr as usize * n + nc as usize;
                    if parent[nid] != -1 {
                        let (a, b) = (find(&mut parent, id), find(&mut parent, nid));
                        if a != b { parent[a] = b as i32; count -= 1; }
                    }
                }
            }
            result.push(count);
        }

        result
    }
}
