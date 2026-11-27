impl Solution {
    pub fn can_see_persons_count(heights: Vec<i32>) -> Vec<i32> {
        let n = heights.len();
        let mut answer = vec![0; n];
        let mut stack: Vec<i32> = Vec::with_capacity(n);

        for i in (0..n).rev() {
            let h = heights[i];
            let mut visible = 0;

            while stack.last().is_some_and(|&top| h > top) {
                stack.pop();
                visible += 1;
            }

            if !stack.is_empty() {
                visible += 1;
            }

            answer[i] = visible;
            stack.push(h);
        }

        answer
    }
}
