impl Solution {
    /// @param n term index (1-based)
    /// @return  the n-th count-and-say term
    pub fn count_and_say(n: i32) -> String {
        let mut result = String::from("1");

        for _ in 1..n {
            let bytes = result.as_bytes();
            let mut next = String::new();
            let mut count = 1usize;

            for i in 1..bytes.len() {
                if bytes[i] == bytes[i - 1] {
                    count += 1;
                } else {
                    next.push_str(&count.to_string());
                    next.push(bytes[i - 1] as char);
                    count = 1;
                }
            }
            if let Some(&last) = bytes.last() {
                next.push_str(&count.to_string());
                next.push(last as char);
            }
            result = next;
        }

        result
    }
}
