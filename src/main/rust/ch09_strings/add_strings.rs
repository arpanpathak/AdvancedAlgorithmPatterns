impl Solution {
    /// @param num1 first number as a string
    /// @param num2 second number as a string
    /// @return     their sum as a string
    pub fn add_strings(num1: String, num2: String) -> String {
        let (b1, b2) = (num1.as_bytes(), num2.as_bytes());
        let (mut i, mut j, mut carry) = (b1.len(), b2.len(), 0u8);
        let mut result = String::with_capacity(b1.len().max(b2.len()) + 1);

        while i > 0 || j > 0 || carry > 0 {
            let mut sum = carry;
            if i > 0 {
                i -= 1;
                sum += b1[i] - b'0';
            }
            if j > 0 {
                j -= 1;
                sum += b2[j] - b'0';
            }
            carry = sum / 10;
            result.push((b'0' + sum % 10) as char);
        }

        result.chars().rev().collect()
    }
}
