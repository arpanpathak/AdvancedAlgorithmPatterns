impl Solution {
    /// @param n unsigned 32-bit integer
    /// @return  the number of set bits in n
    pub fn hamming_weight(mut n: u32) -> i32 {
        let mut count = 0;

        while n != 0 {
            n &= n - 1;             // clear the lowest set bit
            count += 1;
        }

        count
    }
}
