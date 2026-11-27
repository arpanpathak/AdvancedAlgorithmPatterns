struct Fenwick {
    tree: Vec<i32>,
}

impl Fenwick {
    fn new(size: usize) -> Self { Self { tree: vec![0; size + 1] } }

    fn update(&mut self, mut i: usize, delta: i32) {
        while i < self.tree.len() { self.tree[i] += delta; i += i & i.wrapping_neg(); }
    }

    fn query(&self, mut i: usize) -> i32 {
        let mut total = 0;

        while i > 0 { total += self.tree[i]; i -= i & i.wrapping_neg(); }
        total
    }
}

impl Solution {
    /// @param nums input array
    /// @return     count of smaller elements to the right for each position
    pub fn count_smaller(nums: Vec<i32>) -> Vec<i32> {
        let mut sorted = nums.clone();
        sorted.sort_unstable();
        sorted.dedup();

        let rank: std::collections::HashMap<i32, usize> =
            sorted.iter().enumerate().map(|(i, &v)| (v, i + 1)).collect();

        let mut bit = Fenwick::new(sorted.len());
        let mut result = vec![0; nums.len()];

        for i in (0..nums.len()).rev() {
            let r = rank[&nums[i]];
            result[i] = bit.query(r - 1);   // strictly smaller
            bit.update(r, 1);
        }

        result
    }
}
