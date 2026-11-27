impl Solution {
    /// @param x input integer
    /// @return  reversed digits, or 0 on overflow
    pub fn reverse(x: i32) -> i32 {
        let sign = if x < 0 { -1 } else { 1 };
        let mut num = (x as i64).abs();
        let mut reversed: i64 = 0;

        while num != 0 {
            reversed = reversed * 10 + num % 10;
            num /= 10;
        }

        reversed *= sign;
        if reversed < i32::MIN as i64 || reversed > i32::MAX as i64 { 0 } else { reversed as i32 }
    }
}
