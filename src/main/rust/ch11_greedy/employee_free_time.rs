impl Solution {
    /// @param schedule per-employee busy intervals
    /// @return         common free intervals
    pub fn employee_free_time(schedule: Vec<Vec<Vec<i32>>>) -> Vec<Vec<i32>> {
        let mut all: Vec<Vec<i32>> = schedule.into_iter().flatten().collect();
        all.sort_unstable_by_key(|iv| iv[0]);

        let mut free = Vec::new();
        let Some(first) = all.first() else {
            return free;
        };
        let mut prev_end = first[1];

        for iv in &all[1..] {
            if iv[0] > prev_end {
                free.push(vec![prev_end, iv[0]]);
            }
            prev_end = prev_end.max(iv[1]);
        }

        free
    }
}
