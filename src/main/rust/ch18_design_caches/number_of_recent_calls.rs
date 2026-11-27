use std::collections::VecDeque;

struct RecentCounter {
    pings: VecDeque<i32>,
}

impl RecentCounter {
    fn new() -> Self { Self { pings: VecDeque::new() } }

    /// @param t ping time (strictly increasing)
    /// @return  pings in the last 3000 ms
    fn ping(&mut self, t: i32) -> i32 {
        while let Some(&front) = self.pings.front() {
            if front >= t - 3000 { break; }
            self.pings.pop_front();
        }
        self.pings.push_back(t);
        self.pings.len() as i32
    }
}
