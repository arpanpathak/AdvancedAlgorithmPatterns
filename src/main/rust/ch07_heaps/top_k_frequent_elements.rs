use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param nums input array
    /// @param k    how many top-frequency elements to return
    /// @return     the k most frequent elements
    pub fn top_k_frequent(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let mut freq: HashMap<i32, i32> = HashMap::new();

        for num in nums {                                  // Phase 1: count
            *freq.entry(num).or_insert(0) += 1;
        }

        // Phase 2: min-heap of size k.
        // BinaryHeap is a max-heap; Reverse makes (count, num) sort ascending.
        let mut heap: BinaryHeap<(Reverse<i32>, i32)> = BinaryHeap::new();

        for (num, count) in freq {
            heap.push((Reverse(count), num));
            if heap.len() > k as usize {
                heap.pop();                                // evict the least frequent
            }
        }
        heap.into_iter().map(|(_, num)| num).collect()
    }
}
