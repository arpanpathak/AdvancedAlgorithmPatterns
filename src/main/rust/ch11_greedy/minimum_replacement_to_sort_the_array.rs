impl Solution {
    /// @param nums input array (mutated)
    /// @return     min splitting operations
    pub fn minimum_replacement(mut nums: Vec<i32>) -> i64 {
        let mut answer = 0i64;
        if nums.len() < 2 {
            return 0;
        }

        for i in (0..nums.len() - 1).rev() {
            if nums[i] <= nums[i + 1] {
                continue;
            }
            let curr = nums[i] as i64;
            let bound = nums[i + 1] as i64;
            let pieces = (curr + bound - 1) / bound;
            answer += pieces - 1;
            nums[i] = (curr / pieces) as i32;
        }

        answer
    }
}
