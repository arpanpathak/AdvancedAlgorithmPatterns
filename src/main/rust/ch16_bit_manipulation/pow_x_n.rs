impl Solution {
    /// @param x base
    /// @param n exponent (may be negative)
    /// @return  x raised to n
    pub fn my_pow(x: f64, n: i32) -> f64 {
        let mut base = x;
        let mut exp = n as i64;                // i64: i32::MIN safe
        if exp < 0 {
            base = 1.0 / base;
            exp = -exp;
        }

        let mut result = 1.0;

        while exp > 0 {
            if exp % 2 == 1 {
                result *= base;                // this bit is set
            }
            base *= base;                      // square for the next bit
            exp /= 2;
        }

        result
    }
}
