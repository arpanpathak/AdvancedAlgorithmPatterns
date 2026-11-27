impl Solution {
    /// @param n positive integer
    /// @return  smallest number >= n whose bits are all set
    pub fn smallest_number(n: i32) -> i32 {
        if n <= 1 {
            return 1;
        }

        let mut msb = 0u32;

        while (1i64 << msb) <= n as i64 {
            msb += 1;                   // position above n's top bit
        }
        ((1i64 << msb) - 1) as i32      // all bits set up to that position
    }
}
