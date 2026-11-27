impl Solution {
    /// @param s binary number string
    /// @return  steps to reduce to 1
    pub fn num_steps(s: String) -> i32 {
        let mut steps = 0;
        let mut carry = 0;

        for &b in s.as_bytes()[1..].iter().rev() {
            let digit = (b - b'0') as i32 + carry;

            if digit % 2 == 1 {
                steps += 2;     // add 1 (even) + divide by 2
                carry = 1;
            } else {
                steps += 1;     // divide by 2
            }
        }
        steps + carry
    }
}
