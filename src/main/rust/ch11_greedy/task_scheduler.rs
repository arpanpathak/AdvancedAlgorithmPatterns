impl Solution {
    /// @param tasks task types (each takes one unit)
    /// @param n     minimum separation between identical tasks
    /// @return      minimum total time (tasks + idle)
    pub fn least_interval(tasks: Vec<char>, n: i32) -> i32 {
        let mut freq = [0i32; 26];

        for c in &tasks {
            freq[(*c as u8 - b'A') as usize] += 1;
        }

        let max_freq = freq.into_iter().max().unwrap_or(0);
        let max_count = freq.into_iter().filter(|&f| f == max_freq).count() as i32;

        (tasks.len() as i32).max((max_freq - 1) * (n + 1) + max_count)
    }
}
