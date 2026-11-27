use std::cmp::Ordering;

impl Solution {
    /// @param nums   the sorted array of distinct integers
    /// @param target the value to find or insert
    /// @return       the index of target if present, else the index where it would be inserted
    pub fn search_insert(nums: Vec<i32>, target: i32) -> i32 {
        let (mut start, mut end) = (0usize, nums.len()); // end is exclusive

        while start < end {
            let mid = start + (end - start) / 2;
            match nums[mid].cmp(&target) {
                Ordering::Equal => return mid as i32,
                Ordering::Greater => end = mid,
                Ordering::Less => start = mid + 1,
            }
        }
        start as i32
    }
}
