impl Solution {
    /// @param n number string
    /// @param x digit to insert
    /// @return  maximized string
    pub fn max_value(n: String, x: i32) -> String {
        let negative = n.starts_with('-');
        let xc = (b'0' + x as u8) as char;
        let start = usize::from(negative);

        let idx = n
            .char_indices()
            .skip(start)
            .find(|&(_, c)| if negative { c > xc } else { c < xc })
            .map_or(n.len(), |(i, _)| i);

        format!("{}{}{}", &n[..idx], xc, &n[idx..])
    }
}
