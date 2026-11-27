impl Solution {
    pub fn min_moves(nums: Vec<i32>) -> i32 {
        let Some(&min_val) = nums.iter().min() else {
            return 0;
        };

        nums.iter().map(|&num| num - min_val).sum()
    }
}
