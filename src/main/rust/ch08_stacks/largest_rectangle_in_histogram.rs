impl Solution {
    /// @param heights bar heights
    /// @return        area of the largest rectangle in the histogram
    pub fn largest_rectangle_area(mut heights: Vec<i32>) -> i32 {
        heights.push(0); // sentinel: flushes all remaining bars
        let mut stack: Vec<usize> = Vec::new();
        let mut max_area = 0;

        for (i, &curr) in heights.iter().enumerate() {
            while stack.last().is_some_and(|&top| heights[top] > curr) {
                let Some(top) = stack.pop() else { break };
                let width = stack.last().map_or(i, |&prev| i - prev - 1);
                max_area = max_area.max(heights[top] * width as i32);
            }
            stack.push(i);
        }

        max_area
    }
}
