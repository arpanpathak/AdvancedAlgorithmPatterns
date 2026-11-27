impl Solution {
    /// @param s expression with + - ( ) and spaces
    /// @return  the evaluated value
    pub fn calculate(s: String) -> i32 {
        let mut result: i64 = 0;
        let mut number: i64 = 0;
        let mut sign: i64 = 1;
        let mut signs: Vec<i64> = vec![1];

        for c in s.chars() {
            match c {
                '0'..='9' => number = number * 10 + (c as i64 - '0' as i64),
                '+' => {
                    result += sign * number;
                    number = 0;
                    sign = signs.last().map_or(1, |&v| v);
                }
                '-' => {
                    result += sign * number;
                    number = 0;
                    sign = -signs.last().map_or(1, |&v| v);
                }
                '(' => signs.push(sign),
                ')' => { signs.pop(); }
                _ => {}
            }
        }
        (result + sign * number) as i32
    }
}
