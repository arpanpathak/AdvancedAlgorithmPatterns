impl Solution {
    /// @param num1 first number
    /// @param num2 second number
    /// @return     product string
    pub fn multiply(num1: String, num2: String) -> String {
        if num1 == "0" || num2 == "0" {
            return "0".to_string();
        }

        let (a, b) = (num1.as_bytes(), num2.as_bytes());
        let mut result = vec![0u32; a.len() + b.len()];

        for i in (0..a.len()).rev() {
            for j in (0..b.len()).rev() {
                let product = u32::from(a[i] - b'0') * u32::from(b[j] - b'0');
                let sum = product + result[i + j + 1];
                result[i + j + 1] = sum % 10;
                result[i + j] += sum / 10;
            }
        }

        let out: String = result
            .into_iter()
            .skip_while(|&d| d == 0)
            .map(|d| (b'0' + d as u8) as char)
            .collect();
        if out.is_empty() { "0".to_string() } else { out }
    }
}
