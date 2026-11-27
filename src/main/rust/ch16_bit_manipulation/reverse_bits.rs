impl Solution {
    /// @param n unsigned 32-bit integer
    /// @return  its bits reversed
    pub fn reverse_bits(mut n: u32) -> u32 {
        let mut result: u32 = 0;

        for _ in 0..32 {
            result = (result << 1) | (n & 1);   // shift left and add the lowest bit
            n >>= 1;
        }

        result
    }
}
