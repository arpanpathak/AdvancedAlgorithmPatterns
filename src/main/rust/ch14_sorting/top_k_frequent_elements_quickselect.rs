use rand::Rng;
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    how many top-frequency elements to return
    /// @return     the k most frequent elements (any order)
    pub fn top_k_frequent(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let mut freq: HashMap<i32, i32> = HashMap::new();

        for x in nums { *freq.entry(x).or_insert(0) += 1; }        // count frequencies

        let mut unique: Vec<i32> = freq.keys().map(|&k| k).collect();

        fn partition(unique: &mut Vec<i32>, start: usize, end: usize,
                     freq: &HashMap<i32, i32>) -> usize {
            let pivot_idx = start + rand::thread_rng().gen_range(0..end - start + 1);
            unique.swap(pivot_idx, end);
            let pivot = freq[&unique[end]];

            let mut i = start;

            for j in start..end {
                if freq[&unique[j]] >= pivot {        // high frequency first
                    unique.swap(i, j);
                    i += 1;
                }
            }
            unique.swap(i, end);
            i
        }

        let k = k as usize;
        let (mut start, mut end) = (0, unique.len() - 1);

        while start < end {
            let pivot_index = partition(&mut unique, start, end, &freq);
            if pivot_index < k - 1 { start = pivot_index + 1; }
            else if pivot_index > k - 1 { end = pivot_index - 1; }
            else { break; }
        }
        unique.truncate(k);                            // the k most frequent
        unique
    }
}
