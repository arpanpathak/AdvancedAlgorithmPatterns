impl Solution {
    /// @param tokens RPN tokens (integers and operators)
    /// @return       the evaluated result
    pub fn eval_rpn(tokens: Vec<String>) -> i32 {
        let mut stack: Vec<i32> = Vec::new();

        for token in &tokens {
            if let Ok(num) = token.parse::<i32>() {
                stack.push(num);
                continue;
            }
            let (Some(b), Some(a)) = (stack.pop(), stack.pop()) else {
                continue;
            };
            let result = match token.as_str() {
                "+" => a + b,
                "-" => a - b,
                "*" => a * b,
                _ => a / b, // Rust integer division truncates toward zero
            };
            stack.push(result);
        }

        stack.pop().unwrap_or(0)
    }
}
