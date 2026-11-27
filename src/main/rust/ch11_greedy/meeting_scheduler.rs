impl Solution {
    /// @param slots1   person 1's free slots
    /// @param slots2   person 2's free slots
    /// @param duration meeting length
    /// @return         earliest common slot, or []
    pub fn min_available_duration(
        mut slots1: Vec<Vec<i32>>,
        mut slots2: Vec<Vec<i32>>,
        duration: i32,
    ) -> Vec<i32> {
        slots1.sort_unstable();
        slots2.sort_unstable();

        let (mut i, mut j) = (0, 0);

        while i < slots1.len() && j < slots2.len() {
            let start = slots1[i][0].max(slots2[j][0]);
            let end = slots1[i][1].min(slots2[j][1]);

            if end - start >= duration {
                return vec![start, start + duration];
            }

            if slots1[i][1] < slots2[j][1] {
                i += 1;
            } else {
                j += 1;
            }
        }
        vec![]
    }
}
