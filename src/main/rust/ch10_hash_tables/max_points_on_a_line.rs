use std::collections::HashMap;

impl Solution {
    /// @param points point coordinates
    /// @return       max points on a single line
    pub fn max_points(points: Vec<Vec<i32>>) -> i32 {
        if points.len() <= 2 { return points.len() as i32; }

        let mut best = 1;

        for i in 0..points.len() {
            let mut same = 1;
            let mut slopes: HashMap<i64, i32> = HashMap::new();

            for j in (i + 1)..points.len() {
                let (dx, dy) = (points[j][0] - points[i][0], points[j][1] - points[i][1]);

                if dx == 0 && dy == 0 { same += 1; best = best.max(same); continue; }

                // normalized slope key: dy/g, dx/g (avoids float collisions)
                let g = gcd(dx.abs(), dy.abs());
                let key = (dy / g * 20001 + dx / g) as i64;
                *slopes.entry(key).or_insert(0) += 1;
                best = best.max(slopes[&key] + same);
            }
        }

        best
    }
}

fn gcd(mut a: i32, mut b: i32) -> i32 {
    while b != 0 { let t = a % b; a = b; b = t; }
    a
}
