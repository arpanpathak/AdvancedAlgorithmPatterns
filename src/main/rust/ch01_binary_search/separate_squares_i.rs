impl Solution {
    pub fn separate_squares(squares: Vec<Vec<i32>>) -> f64 {
        let mut low = f64::INFINITY;
        let mut high = f64::NEG_INFINITY;
        let mut total_area = 0.0_f64;

        for sq in &squares {
            let y = sq[1] as f64;
            let side = sq[2] as f64;
            low = low.min(y);
            high = high.max(y + side);
            total_area += side * side;
        }

        let half_area = total_area / 2.0;

        for _ in 0..60 {
            if high - low <= 1e-6 {
                break;
            }

            let mid = low + (high - low) / 2.0;
            if Self::area_below(&squares, mid) < half_area {
                low = mid;
            } else {
                high = mid;
            }
        }

        high
    }

    fn area_below(squares: &[Vec<i32>], y_line: f64) -> f64 {
        let mut area = 0.0_f64;

        for sq in squares {
            let y = sq[1] as f64;
            let side = sq[2] as f64;
            if y + side <= y_line {
                area += side * side;
            } else if y < y_line {
                area += side * (y_line - y);
            }
        }

        area
    }
}
