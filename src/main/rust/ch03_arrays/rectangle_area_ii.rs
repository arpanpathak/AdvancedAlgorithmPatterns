impl Solution {
    /// @param rectangles [x1, y1, x2, y2] list
    /// @return          union area mod 1e9+7
    pub fn rectangle_area(rectangles: Vec<Vec<i32>>) -> i32 {
        const MOD: i64 = 1_000_000_007;

        let mut xs: Vec<i32> = rectangles.iter().flat_map(|r| [r[0], r[2]]).collect();
        xs.sort_unstable();
        xs.dedup();

        let mut total: i64 = 0;

        for w in xs.windows(2) {
            let (x1, x2) = (w[0], w[1]);
            let mut ys: Vec<(i32, i32)> = rectangles
                .iter()
                .filter(|r| r[0] <= x1 && x2 <= r[2])
                .map(|r| (r[1], r[3]))
                .collect();
            if ys.is_empty() {
                continue;
            }
            ys.sort_unstable();

            let mut height: i64 = 0;
            let (mut bottom, mut top) = (-1, -1);

            for (y1, y2) in ys {
                if y1 > top {
                    height += (top - bottom) as i64;
                    bottom = y1;
                    top = y2;
                } else {
                    top = top.max(y2);
                }
            }
            height += (top - bottom) as i64;

            total = (total + (x2 - x1) as i64 * height) % MOD;
        }
        total as i32
    }
}
