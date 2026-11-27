impl Solution {
    /// @param n    function count
    /// @param logs execution logs
    /// @return     exclusive time per function
    pub fn exclusive_time(n: i32, logs: Vec<String>) -> Vec<i32> {
        let mut result = vec![0; n as usize];
        let mut stack: Vec<usize> = Vec::new();
        let mut prev = 0;

        for log in &logs {
            let mut parts = log.split(':');
            let id: usize = parts.next().and_then(|s| s.parse().ok()).unwrap_or(0);
            let is_start = parts.next() == Some("start");
            let time: i32 = parts.next().and_then(|s| s.parse().ok()).unwrap_or(0);

            if is_start {
                if let Some(&top) = stack.last() {
                    result[top] += time - prev;
                }
                stack.push(id);
                prev = time;
            } else {
                result[id] += time - prev + 1;
                stack.pop();
                prev = time + 1;
            }
        }

        result
    }
}
