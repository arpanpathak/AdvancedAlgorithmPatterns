use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, VecDeque};

impl Solution {
    /// @param s input string
    /// @return  rearrangement with no equal adjacent characters, or ""
    pub fn reorganize_string(s: String) -> String {
        let mut count: HashMap<char, i32> = HashMap::new();

        for c in s.chars() {
            *count.entry(c).or_insert(0) += 1;
        }

        let max_count = count.values().max().map_or(0, |&v| v);
        if max_count > (s.len() as i32 + 1) / 2 {
            return String::new();
        }

        let mut heap: BinaryHeap<(i32, Reverse<char>)> = count
            .into_iter()
            .map(|(c, n)| (n, Reverse(c)))
            .collect();
        let mut wait: VecDeque<(i32, Reverse<char>)> = VecDeque::new();
        let mut result = String::with_capacity(s.len());

        while let Some((n, Reverse(c))) = heap.pop() {
            result.push(c);
            wait.push_back((n - 1, Reverse(c)));

            if wait.len() > 1 {
                if let Some(released) = wait.pop_front() {
                    if released.0 > 0 {
                        heap.push(released);
                    }
                }
            }
        }
        if result.len() == s.len() { result } else { String::new() }
    }
}
