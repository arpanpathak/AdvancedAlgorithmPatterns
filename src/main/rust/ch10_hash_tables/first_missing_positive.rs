impl Solution {
    /// @param nums input array
    /// @return     smallest positive integer missing from nums
    pub fn first_missing_positive(nums: &mut Vec<i32>) -> i32 {
        let n = nums.len();

        for v in nums.iter_mut() {                       // sanitize non-positives
            if *v <= 0 { *v = n as i32 + 1; }
        }

        for i in 0..n {                                  // mark presence via the sign
            let v = nums[i].abs() as usize;
            if v >= 1 && v <= n && nums[v - 1] > 0 {
                nums[v - 1] = -nums[v - 1];
            }
        }

        for i in 0..n {                                  // first unmarked cell
            if nums[i] > 0 { return i as i32 + 1; }
        }
        n as i32 + 1
    }
}
