use rand::Rng;

struct Solution {
    prefix: Vec<i32>,
}

impl Solution {
    fn new(w: Vec<i32>) -> Self {
        let mut prefix = Vec::with_capacity(w.len());
        let mut total = 0;

        for weight in w {
            total += weight;
            prefix.push(total);
        }
        Self { prefix }
    }

    /// @return an index proportional to its weight
    fn pick_index(&self) -> i32 {
        let total = *self.prefix.last().unwrap();
        let r = rand::thread_rng().gen_range(1..=total);

        let mut left = 0;
        let mut right = self.prefix.len() - 1;

        while left < right {
            let mid = left + (right - left) / 2;
            if self.prefix[mid] < r { left = mid + 1; } else { right = mid; }
        }
        left as i32
    }
}
