impl Solution {
    /// @param num non-negative integer
    /// @return    English words representation
    pub fn number_to_words(num: i32) -> String {
        const LESS20: [&str; 20] = [
            "", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
            "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen",
            "Eighteen", "Nineteen",
        ];
        const TENS: [&str; 10] = [
            "", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety",
        ];
        const THOUSANDS: [&str; 4] = ["", "Thousand", "Million", "Billion"];

        fn dfs(n: i32) -> String {
            match n {
                0 => String::new(),
                1..=19 => LESS20[n as usize].to_string(),
                20..=99 => format!("{} {}", TENS[(n / 10) as usize], LESS20[(n % 10) as usize])
                    .trim()
                    .to_string(),
                _ => format!("{} Hundred {}", LESS20[(n / 100) as usize], dfs(n % 100))
                    .trim()
                    .to_string(),
            }
        }

        if num == 0 {
            return "Zero".to_string();
        }

        let mut parts = Vec::new();
        let (mut n, mut i) = (num, 0);

        while n > 0 {
            if n % 1000 != 0 {
                let block = format!("{} {}", dfs(n % 1000), THOUSANDS[i])
                    .trim()
                    .to_string();
                parts.push(block);
            }
            n /= 1000;
            i += 1;
        }
        parts.reverse();
        parts.join(" ")
    }
}
