impl Solution {
    pub fn smallest_subsequence(s: String) -> String {
        let bytes = s.as_bytes();
        let mut last_index = [0usize; 26];

        for (i, &b) in bytes.iter().enumerate() {
            last_index[(b - b'a') as usize] = i;
        }

        let mut in_stack = [false; 26];
        let mut stack: Vec<u8> = Vec::with_capacity(26);

        for (i, &b) in bytes.iter().enumerate() {
            let idx = (b - b'a') as usize;
            if in_stack[idx] {
                continue;
            }

            while stack
                .last()
                .is_some_and(|&top| top > b && last_index[(top - b'a') as usize] > i)
            {
                if let Some(popped) = stack.pop() {
                    in_stack[(popped - b'a') as usize] = false;
                }
            }

            stack.push(b);
            in_stack[idx] = true;
        }

        String::from_utf8(stack).unwrap_or_default()
    }
}
