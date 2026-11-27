impl Solution {
    /// @param height wall heights
    /// @return      maximum water a pair of walls can hold
    pub fn max_area(height: Vec<i32>) -> i32 {
        let (mut start, mut end) = (0usize, height.len() - 1);
        let mut best = 0;

        while start < end {
            best = best.max(height[start].min(height[end]) * (end - start) as i32);

            if height[start] <= height[end] {
                start += 1;
            } else {
                end -= 1;
            }
        }

        best
    }
}
