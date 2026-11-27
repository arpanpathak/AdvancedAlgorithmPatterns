use std::collections::VecDeque;

struct MovingAverage {
    window: VecDeque<i32>,
    size: usize,
    sum: i64,
}

impl MovingAverage {
    fn new(size: i32) -> Self {
        Self { window: VecDeque::new(), size: size as usize, sum: 0 }
    }

    /// @param val new value
    /// @return    average of the last `size` values
    fn next(&mut self, val: i32) -> f64 {
        self.window.push_back(val);
        self.sum += val as i64;

        if self.window.len() > self.size {
            self.sum -= self.window.pop_front().unwrap() as i64;
        }
        self.sum as f64 / self.window.len() as f64
    }
}
