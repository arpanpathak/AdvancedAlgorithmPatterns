impl Solution {
    /// @param height bar heights
    /// @return      total water trapped
    pub fn trap(height: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, height.len() - 1);
        let (mut left_max, mut right_max, mut water) = (0, 0, 0);

        while left <= right {
            if height[left] <= height[right] {
                water += (left_max - height[left]).max(0);   // decided by leftMax
                left_max = left_max.max(height[left]);
                left += 1;
            } else {
                water += (right_max - height[right]).max(0); // decided by rightMax
                right_max = right_max.max(height[right]);
                right -= 1;
            }
        }

        water
    }
}
