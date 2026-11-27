use std::collections::HashMap;

impl Solution {
    pub fn find_non_programmer_string_sections(t: String) -> i32 {
        let mut target_freq: HashMap<u8, usize> = HashMap::new();

        for &b in b"programmer" {
            *target_freq.entry(b).or_insert(0) += 1;
        }

        let bytes = t.as_bytes();
        let mut window_freq: HashMap<u8, usize> = HashMap::new();
        let mut window_start: usize = 0;
        let mut matched_sum: usize = 0;

        for (i, &ch) in bytes.iter().enumerate() {
            if !target_freq.contains_key(&ch) {
                continue;
            }

            *window_freq.entry(ch).or_insert(0) += 1;
            let mut min_window_len: Option<usize> = None;

            while window_start <= i && Self::is_matched(&target_freq, &window_freq) {
                let len = i - window_start + 1;
                min_window_len = Some(min_window_len.map_or(len, |best| best.min(len)));

                let start_char = bytes[window_start];
                if let Some(count) = window_freq.get_mut(&start_char) {
                    *count -= 1;
                    if *count == 0 {
                        window_freq.remove(&start_char);
                    }
                }
                window_start += 1;
            }

            if let Some(best_len) = min_window_len {
                matched_sum += best_len;
                window_freq.clear();
                window_start = i + 1;
            }
        }

        (bytes.len() - matched_sum) as i32
    }

    fn is_matched(target: &HashMap<u8, usize>, window: &HashMap<u8, usize>) -> bool {
        target
            .iter()
            .all(|(ch, &need)| window.get(ch).is_some_and(|&have| have >= need))
    }
}
