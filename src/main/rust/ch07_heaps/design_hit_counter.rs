use std::collections::VecDeque;

struct HitCounter {
    hits: VecDeque<i32>,
}

impl HitCounter {
    fn new() -> Self {
        Self { hits: VecDeque::new() }
    }

    /// @param timestamp record a hit at this time
    fn hit(&mut self, timestamp: i32) {
        self.hits.push_back(timestamp);
    }

    /// @param timestamp query time
    /// @return         hits in the last 300 seconds
    fn get_hits(&mut self, timestamp: i32) -> i32 {
        while self.hits.front().is_some_and(|&front| front <= timestamp - 300) {
            self.hits.pop_front();
        }
        self.hits.len() as i32
    }
}
