impl Solution {
    /// @param heights building heights
    /// @return        indices with an ocean view
    pub fn find_buildings(heights: Vec<i32>) -> Vec<i32> {
        let mut result = Vec::new();
        let mut max_height = 0;

        for (i, &h) in heights.iter().enumerate().rev() {
            if h > max_height {
                result.push(i as i32);
                max_height = h;
            }
        }

        result.reverse();
        result
    }
}
