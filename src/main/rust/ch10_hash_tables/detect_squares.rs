use std::collections::HashMap;

struct DetectSquares {
    counts: HashMap<(i32, i32), i32>,
}

impl DetectSquares {
    fn new() -> Self {
        Self { counts: HashMap::new() }
    }

    /// @param point point to add
    fn add(&mut self, point: Vec<i32>) {
        *self.counts.entry((point[0], point[1])).or_insert(0) += 1;
    }

    /// @param point query corner
    /// @return      number of squares with this corner
    fn count(&self, point: Vec<i32>) -> i32 {
        let (x, y) = (point[0], point[1]);
        let mut total = 0;

        for (&(px, py), &c) in &self.counts {
            if x != px && y != py && (x - px).abs() == (y - py).abs() {
                total += c
                    * self.counts.get(&(x, py)).map(|&v| v).unwrap_or(0)
                    * self.counts.get(&(px, y)).map(|&v| v).unwrap_or(0);
            }
        }

        total
    }
}
