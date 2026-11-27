impl Solution {
    /// @param words     words to format
    /// @param max_width line width
    /// @return          justified lines
    pub fn full_justify(words: Vec<String>, max_width: i32) -> Vec<String> {
        let max_w = max_width as usize;
        let mut result = Vec::new();
        let mut line: Vec<&str> = Vec::new();
        let mut length = 0;

        for word in &words {
            if length + word.len() + line.len() > max_w {
                result.push(Self::justify(&line, length, max_w, false));
                line.clear();
                length = 0;
            }
            line.push(word);
            length += word.len();
        }
        result.push(Self::justify(&line, length, max_w, true));
        result
    }

    fn justify(words: &[&str], len: usize, max_w: usize, last: bool) -> String {
        let gaps = words.len() - 1;
        if last || gaps == 0 {
            return format!("{:<width$}", words.join(" "), width = max_w);
        }

        let spaces = max_w - len;
        let (base, extra) = (spaces / gaps, spaces % gaps);
        let mut out = String::with_capacity(max_w);

        for (i, w) in words.iter().enumerate() {
            out.push_str(w);
            if i < gaps {
                let pad = base + usize::from(i < extra);
                out.extend(std::iter::repeat(' ').take(pad));
            }
        }

        out
    }
}
