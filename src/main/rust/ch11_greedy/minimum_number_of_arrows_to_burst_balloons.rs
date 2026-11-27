impl Solution {
    /// @param points balloon spans [x_start, x_end]
    /// @return       minimum arrows to burst all balloons
    pub fn find_min_arrow_shots(mut points: Vec<Vec<i32>>) -> i32 {
        if points.is_empty() {
            return 0;
        }
        points.sort_unstable_by_key(|p| p[1]);

        let mut arrows = 1;
        let mut cluster_end = points[0][1];

        for p in &points[1..] {
            if cluster_end < p[0] {
                arrows += 1;
                cluster_end = p[1];
            }
        }

        arrows
    }
}
