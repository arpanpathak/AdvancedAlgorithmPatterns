use std::cmp::Ordering;

impl Solution {
    /// @param x non-negative integer
    /// @return  integer square root (floor)
    pub fn my_sqrt(x: i32) -> i32 {
        if x < 2 {
            return x;
        }

        let target = x as i64;
        let (mut left, mut right) = (1i64, target);

        while left <= right {
            let mid = left + (right - left) / 2;
            match (mid * mid).cmp(&target) {
                Ordering::Less => left = mid + 1,
                Ordering::Greater => right = mid - 1,
                Ordering::Equal => return mid as i32,
            }
        }
        right as i32
    }
}
