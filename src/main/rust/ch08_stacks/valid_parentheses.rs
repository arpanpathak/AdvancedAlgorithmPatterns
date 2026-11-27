impl Solution {
    /// @param s input string of bracket characters
    /// @return  true iff every opener is matched in correct nesting order
    pub fn is_valid(s: String) -> bool {
        let mut stack = Vec::with_capacity(s.len());

        for c in s.chars() {
            match c {
                '(' | '[' | '{' => stack.push(c),
                ')' if stack.pop() == Some('(') => {}
                ']' if stack.pop() == Some('[') => {}
                '}' if stack.pop() == Some('{') => {}
                _ => return false,
            }
        }

        stack.is_empty()
    }
}
