use std::collections::HashMap;

impl Solution {
    pub fn count_trapezoids(points: Vec<Vec<i32>>) -> i32 {
        const MOD: i64 = 1_000_000_007;
        let mut y_counts: HashMap<i32, i64> = HashMap::with_capacity(points.len());

        for p in &points {
            *y_counts.entry(p[1]).or_insert(0) += 1;
        }

        let mut result: i64 = 0;
        let mut prefix_sum: i64 = 0;

        for &count in y_counts.values() {
            if count >= 2 {
                let comb = (count * (count - 1) / 2) % MOD;
                result = (result + prefix_sum * comb) % MOD;
                prefix_sum = (prefix_sum + comb) % MOD;
            }
        }

        result as i32
    }
}
