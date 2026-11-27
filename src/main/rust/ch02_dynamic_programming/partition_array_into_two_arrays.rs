impl Solution {
    /// @param nums even-length array
    /// @return     min equal-size partition difference
    pub fn minimum_difference(nums: Vec<i32>) -> i32 {
        let half = nums.len() / 2;
        let total: i32 = nums.iter().sum();

        let sums_by_size = |slice: &[i32]| -> Vec<Vec<i32>> {
            let mut buckets = vec![Vec::new(); half + 1];

            for mask in 0usize..(1 << half) {
                let mut sum = 0;

                for (i, &val) in slice.iter().enumerate() {
                    if (mask & (1 << i)) != 0 {
                        sum += val;
                    }
                }
                buckets[mask.count_ones() as usize].push(sum);
            }

            buckets
        };

        let left = sums_by_size(&nums[..half]);
        let mut right = sums_by_size(&nums[half..]);

        for bucket in &mut right {
            bucket.sort_unstable();
        }

        let mut best = i32::MAX;

        for k in 0..=half {
            let rs = &right[half - k];

            for &ls in &left[k] {
                let target = total / 2 - ls;
                let idx = rs.partition_point(|&x| x < target);

                for c in [idx.saturating_sub(1), idx, idx + 1] {
                    if let Some(&r_val) = rs.get(c) {
                        best = best.min((total - 2 * (ls + r_val)).abs());
                    }
                }
            }
        }

        best
    }
}
