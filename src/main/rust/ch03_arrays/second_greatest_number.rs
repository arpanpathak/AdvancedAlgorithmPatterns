impl Solution {
    pub fn second_greatest_number(mut digits: Vec<i32>) -> Option<i32> {
        digits.sort_unstable_by(|a, b| b.cmp(a));

        for i in (1..digits.len()).rev() {
            if digits[i] < digits[i - 1] {
                digits.swap(i, i - 1);

                let mut value = 0;

                for d in digits {
                    value = value * 10 + d;
                }

                return Some(value);
            }
        }

        None
    }
}
