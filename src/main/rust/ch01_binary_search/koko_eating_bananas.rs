impl Solution {
    /// @param piles the number of bananas in each pile
    /// @param h     the number of hours the guards are away (h >= piles.len())
    /// @return      the minimum integer speed k such that all piles finish within h hours
    pub fn min_eating_speed(piles: Vec<i32>, h: i32) -> i32 {
        let Some(&max_pile) = piles.iter().max() else {
            return 0;
        };

        let mut left: u64 = 1;
        let mut right: u64 = max_pile as u64;

        while left < right {
            let mid: u64 = left + (right - left) / 2;
            let hours: u64 = piles.iter().map(|&p| (p as u64).div_ceil(mid)).sum();

            if hours <= h as u64 {
                right = mid;
            } else {
                left = mid + 1;
            }
        }

        left as i32
    }
}
