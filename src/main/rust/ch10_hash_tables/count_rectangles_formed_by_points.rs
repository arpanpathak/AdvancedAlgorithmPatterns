use std::collections::HashSet;

impl Solution {
    /// @param points list of (x, y)
    /// @return       number of axis-aligned rectangles
    pub fn count_rectangles(points: Vec<Vec<i32>>) -> i32 {
        let set: HashSet<(i32, i32)> = points.iter().map(|p| (p[0], p[1])).collect();
        let mut count = 0;

        for i in 0..points.len() {
            for j in (i + 1)..points.len() {
                let (x1, y1) = (points[i][0], points[i][1]);
                let (x2, y2) = (points[j][0], points[j][1]);

                if x1 == x2 || y1 == y2 {
                    continue; // not a diagonal
                }

                if set.contains(&(x1, y2)) && set.contains(&(x2, y1)) {
                    count += 1; // the other two corners exist
                }
            }
        }
        count / 2 // each rectangle counted twice
    }
}
