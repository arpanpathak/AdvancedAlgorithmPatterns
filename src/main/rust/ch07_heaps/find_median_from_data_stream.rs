use std::cmp::Reverse;
use std::collections::BinaryHeap;

struct MedianFinder {
    lower: BinaryHeap<i32>,          // max-heap: largest lower element on top
    upper: BinaryHeap<Reverse<i32>>, // min-heap via Reverse: smallest upper on top
}

impl MedianFinder {
    fn new() -> Self {
        Self {
            lower: BinaryHeap::new(),
            upper: BinaryHeap::new(),
        }
    }

    /// @param num integer to add to the stream
    fn add_num(&mut self, num: i32) {
        self.upper.push(Reverse(num));
        if let Some(Reverse(smallest_upper)) = self.upper.pop() {
            self.lower.push(smallest_upper);
        }

        if self.upper.len() < self.lower.len() {
            if let Some(largest_lower) = self.lower.pop() {
                self.upper.push(Reverse(largest_lower));
            }
        }
    }

    /// @return the median of all numbers seen so far
    fn find_median(&self) -> f64 {
        let Some(&Reverse(upper_min)) = self.upper.peek() else {
            return 0.0;
        };
        if self.upper.len() > self.lower.len() {
            return upper_min as f64;
        }
        let lower_max = self.lower.peek().map_or(upper_min, |&v| v);
        (lower_max + upper_min) as f64 / 2.0
    }
}
