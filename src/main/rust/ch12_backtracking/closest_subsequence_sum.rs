use std::collections::HashSet;

impl Solution {
    /// @param nums input array
    /// @param goal target sum
    /// @return     min |subsequence sum - goal|
    pub fn min_abs_difference(nums: Vec<i32>, goal: i32) -> i32 {
        fn generate(slice: &[i32]) -> Vec<i32> {
            let count = slice.len();
            let mut sums = Vec::with_capacity(1 << count);

            for mask in 0..(1usize << count) {
                let mut sum = 0;

                for (i, &val) in slice.iter().enumerate() {
                    if mask & (1 << i) != 0 {
                        sum += val;
                    }
                }
                sums.push(sum);
            }

            sums
        }

        let mid = nums.len() / 2;
        let left: HashSet<i32> = generate(&nums[..mid]).into_iter().collect();
        let mut right = generate(&nums[mid..]);
        right.sort_unstable();

        let mut best = i32::MAX;

        for &l in &left {
            let target = goal - l;
            let idx = right.partition_point(|&x| x < target);

            for c in [idx.saturating_sub(1), idx, (idx + 1).min(right.len())] {
                if let Some(&r) = right.get(c) {
                    best = best.min((goal - (l + r)).abs());
                }
            }
        }

        best
    }
}
