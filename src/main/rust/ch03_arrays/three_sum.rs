use std::cmp::Ordering;

impl Solution {
    /// @param nums the input array (may contain duplicates)
    /// @return     all distinct triples summing to zero
    pub fn three_sum(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        nums.sort_unstable();
        let mut result = Vec::new();

        for i in 0..nums.len() {
            if i > 0 && nums[i] == nums[i - 1] {
                continue;
            }
            let (mut start, mut end) = (i + 1, nums.len() - 1);

            while start < end {
                match (nums[i] + nums[start] + nums[end]).cmp(&0) {
                    Ordering::Equal => {
                        result.push(vec![nums[i], nums[start], nums[end]]);

                        while start < end && nums[start] == nums[start + 1] { start += 1; }
                        while start < end && nums[end] == nums[end - 1] { end -= 1; }
                        start += 1;
                        end -= 1;
                    }
                    Ordering::Greater => end -= 1,
                    Ordering::Less => start += 1,
                }
            }
        }

        result
    }
}
