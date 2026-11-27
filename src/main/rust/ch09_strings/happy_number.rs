use std::collections::HashSet;

impl Solution {
    /// @param n input number
    /// @return  true iff happy
    pub fn is_happy(n: i32) -> bool {
        fn next(mut num: i32) -> i32 {
            let mut sum = 0;

            while num > 0 {
                let d = num % 10;
                num /= 10;
                sum += d * d;
            }

            sum
        }

        let mut seen = HashSet::new();
        let mut num = n;

        while num != 1 && seen.insert(num) {
            num = next(num);
        }
        num == 1
    }
}
