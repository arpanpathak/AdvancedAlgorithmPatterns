use rand::Rng;

struct Solution {
    original: Vec<i32>,
}

impl Solution {
    fn new(nums: Vec<i32>) -> Self { Self { original: nums } }

    /// @return the original array
    fn reset(&self) -> Vec<i32> { self.original.clone() }

    /// @return a uniformly random permutation
    fn shuffle(&self) -> Vec<i32> {
        let mut a = self.original.clone();
        let mut rng = rand::thread_rng();

        for i in (1..a.len()).rev() {
            let j = rng.gen_range(0..=i);   // uniform in [0, i]
            a.swap(i, j);
        }

        a
    }
}
