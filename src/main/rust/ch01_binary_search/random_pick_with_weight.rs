use rand::Rng;

struct Solution {
    prefix_sum: Vec<i32>,
    total: i32,
}

impl Solution {
    /// @param w the positive weights; index i must be picked with probability w[i] / sum(w)
    fn new(w: Vec<i32>) -> Self {
        let prefix_sum: Vec<i32> = w
            .into_iter()
            .scan(0, |acc, weight| {
                *acc += weight;
                Some(*acc)
            })
            .collect();
        let total = prefix_sum.last().map_or(0, |&v| v);
        Self { prefix_sum, total }
    }

    /// @return a random index i with probability proportional to w[i]
    fn pick_index(&self) -> i32 {
        let r = rand::thread_rng().gen_range(0..self.total); // [0, total)
        let (mut start, mut end) = (0usize, self.prefix_sum.len());

        while start < end {
            let mid = start + (end - start) / 2;
            if self.prefix_sum[mid] > r {
                end = mid;
            } else {
                start = mid + 1;
            }
        }
        start as i32
    }
}
