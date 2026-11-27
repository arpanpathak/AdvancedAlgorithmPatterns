impl Solution {
    /// @param matrix binary matrix
    /// @return       max all-1s rectangle area
    pub fn maximal_rectangle(matrix: Vec<Vec<char>>) -> i32 {
        fn largest_rectangle_area(heights: &[i32]) -> i32 {
            let mut stack: Vec<usize> = Vec::new();
            let mut best = 0;

            for i in 0..=heights.len() {
                let curr = heights.get(i).map_or(0, |&v| v);

                while stack.last().is_some_and(|&top| heights[top] > curr) {
                    let Some(top) = stack.pop() else { break };
                    let width = stack.last().map_or(i, |&prev| i - prev - 1);
                    best = best.max(heights[top] * width as i32);
                }
                stack.push(i);
            }

            best
        }

        let Some(first_row) = matrix.first() else {
            return 0;
        };
        let mut heights = vec![0; first_row.len()];
        let mut best = 0;

        for row in &matrix {
            for (h, &cell) in heights.iter_mut().zip(row.iter()) {
                *h = if cell == '1' { *h + 1 } else { 0 };
            }
            best = best.max(largest_rectangle_area(&heights));
        }

        best
    }
}
