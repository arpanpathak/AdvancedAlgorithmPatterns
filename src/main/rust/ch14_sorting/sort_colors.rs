impl Solution {
    /// @param nums array of 0s, 1s, 2s (sorted in place, one pass)
    pub fn sort_colors(nums: &mut Vec<i32>) {
        let (mut low, mut high, mut i) = (0usize, nums.len() - 1, 0usize);

        while i <= high {
            match nums[i] {
                0 => { nums.swap(i, low); i += 1; low += 1; }    // 0 into the left region
                1 => { i += 1; }                                 // already home
                _ => {
                    nums.swap(i, high);
                    if high == 0 { break; }
                    high -= 1;
                }                                                // 2 right; i stays
            }
        }
    }
}
