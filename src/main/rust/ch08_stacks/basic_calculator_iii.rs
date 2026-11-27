impl Solution {
    /// @param s expression with + - * / ( ) and spaces
    /// @return  the evaluated value
    pub fn calculate(s: String) -> i32 {
        fn apply(stack: &mut Vec<i64>, op: u8, num: i64) {
            match op {
                b'+' => stack.push(num),
                b'-' => stack.push(-num),
                b'*' => if let Some(top) = stack.last_mut() { *top *= num; },
                b'/' => if let Some(top) = stack.last_mut() { *top /= num; },
                _ => {}
            }
        }

        fn evaluate(bytes: &[u8], index: &mut usize) -> i64 {
            let mut stack: Vec<i64> = Vec::new();
            let mut num: i64 = 0;
            let mut op = b'+';

            while *index < bytes.len() {
                let b = bytes[*index];
                *index += 1;

                match b {
                    b'0'..=b'9' => num = num * 10 + (b - b'0') as i64,
                    b'(' => num = evaluate(bytes, index), // sub-expression -> a term
                    b')' => break,
                    b' ' => {}
                    _ => {
                        apply(&mut stack, op, num);
                        op = b;
                        num = 0;
                    }
                }
            }
            apply(&mut stack, op, num);
            stack.iter().sum()
        }

        let mut index = 0;
        evaluate(s.as_bytes(), &mut index) as i32
    }
}
