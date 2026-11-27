use std::collections::HashMap;

impl Solution {
    pub fn visible_mountains(peaks: Vec<Vec<i32>>) -> i32 {
        let mut counts: HashMap<(i32, i32), usize> = HashMap::with_capacity(peaks.len());

        for peak in &peaks {
            let interval = (peak[0] - peak[1], peak[0] + peak[1]);
            *counts.entry(interval).or_insert(0) += 1;
        }

        let mut sorted: Vec<(i32, i32)> = counts.keys().map(|&k| k).collect();
        sorted.sort_unstable_by(|a, b| a.0.cmp(&b.0).then_with(|| b.1.cmp(&a.1)));

        let mut max_reach = i32::MIN;
        let mut visible_count = 0;

        for interval in sorted {
            if interval.1 > max_reach {
                if counts.get(&interval) == Some(&1) {
                    visible_count += 1;
                }
                max_reach = interval.1;
            }
        }

        visible_count
    }
}
