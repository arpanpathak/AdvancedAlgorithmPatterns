use rand::Rng;
use std::cmp::Ordering;

impl Solution {
    /// @param nums input array
    /// @param k    1-indexed rank (largest)
    /// @return     the k-th largest element
    pub fn find_kth_largest(mut nums: Vec<i32>, k: i32) -> i32 {
        fn partition(nums: &mut [i32], left: usize, right: usize) -> usize {
            let pivot_idx = rand::thread_rng().gen_range(left..=right);
            nums.swap(pivot_idx, right);
            let pivot = nums[right];

            let mut i = left;

            for j in left..right {
                if nums[j] <= pivot {
                    nums.swap(i, j);
                    i += 1;
                }
            }
            nums.swap(i, right);
            i
        }

        let (mut left, mut right) = (0, nums.len() - 1);
        let target = nums.len() - k as usize;

        while left <= right {
            let pivot_index = partition(&mut nums, left, right);
            match pivot_index.cmp(&target) {
                Ordering::Equal => return nums[pivot_index],
                Ordering::Less => left = pivot_index + 1,
                Ordering::Greater => right = pivot_index - 1,
            }
        }
        -1
    }
}
