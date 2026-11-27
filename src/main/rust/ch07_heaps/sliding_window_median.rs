use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param nums the input array
    /// @param k    sliding window size
    /// @return     the median of every window of size k
    pub fn median_sliding_window(nums: Vec<i32>, k: i32) -> Vec<f64> {
        let mut lower: BinaryHeap<i64> = BinaryHeap::new();        // smaller half
        let mut upper: BinaryHeap<Reverse<i64>> = BinaryHeap::new();
        let mut dead: HashMap<i64, i32> = HashMap::new();          // lazy-deletion counter
        let k = k as usize;

        fn prune(lower: &mut BinaryHeap<i64>, upper: &mut BinaryHeap<Reverse<i64>>, dead: &mut HashMap<i64, i32>) {
            while let Some(&x) = lower.peek() {
                let e = dead.entry(x).or_insert(0);
                if *e == 0 { break; }
                *e -= 1; lower.pop();
            }

            while let Some(&Reverse(x)) = upper.peek() {
                let e = dead.entry(x).or_insert(0);
                if *e == 0 { break; }
                *e -= 1; upper.pop();
            }
        }

        fn balance(lower: &mut BinaryHeap<i64>, upper: &mut BinaryHeap<Reverse<i64>>) {
            if lower.len() > upper.len() + 1 { upper.push(Reverse(lower.pop().unwrap())); }
            if upper.len() > lower.len() { lower.push(upper.pop().unwrap().0); }
        }

        let mut result = Vec::new();

        for (i, &num) in nums.iter().enumerate() {
            let x = num as i64;
            if lower.is_empty() || x <= *lower.peek().unwrap() { lower.push(x); }
            else { upper.push(Reverse(x)); }
            balance(&mut lower, &mut upper);

            if i >= k {                                            // mark dead
                *dead.entry(nums[i - k] as i64).or_insert(0) += 1;
            }

            prune(&mut lower, &mut upper, &mut dead);
            balance(&mut lower, &mut upper);                       // pruning shifts sizes!

            if i >= k - 1 {
                result.push(if lower.len() > upper.len() {
                    *lower.peek().unwrap() as f64
                } else {
                    (*lower.peek().unwrap() + upper.peek().unwrap().0) as f64 / 2.0
                });
            }
        }

        result
    }
}
