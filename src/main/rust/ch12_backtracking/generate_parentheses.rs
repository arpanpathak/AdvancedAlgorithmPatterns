impl Solution {
    /// @param n number of parentheses pairs
    /// @return  all well-formed strings of n pairs
    pub fn generate_parenthesis(n: i32) -> Vec<String> {
        let mut result = Vec::new();
        let mut current = String::new();

        fn backtrack(open: i32, close: i32, current: &mut String, result: &mut Vec<String>) {
            if open == 0 && close == 0 {             // all placed: complete
                result.push(current.clone());
                return;
            }

            if open > 0 {                            // a '(' is always legal
                current.push('(');
                backtrack(open - 1, close, current, result);
                current.pop();                       // undo
            }

            if close > open {                        // ')' only while a '(' is open
                current.push(')');
                backtrack(open, close - 1, current, result);
                current.pop();                       // undo
            }
        }

        backtrack(n, n, &mut current, &mut result);
        result
    }
}
