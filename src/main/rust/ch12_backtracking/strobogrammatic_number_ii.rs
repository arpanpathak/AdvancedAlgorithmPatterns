impl Solution {
    /// @param n target length
    /// @return  all length-n strobogrammatic numbers
    pub fn find_strobogrammatic(n: i32) -> Vec<String> {
        let pairs = [("0", "0"), ("1", "1"), ("6", "9"), ("8", "8"), ("9", "6")];

        fn generate(n: i32, current: i32, pairs: &[(&str, &str)]) -> Vec<String> {
            if current == 0 { return vec![String::new()]; }
            if current == 1 { return vec!["0".into(), "1".into(), "8".into()]; }

            let mut result = Vec::new();

            for &(l, r) in pairs {
                if current == n && l == "0" { continue; }

                for inner in generate(n, current - 2, pairs) {
                    result.push(format!("{}{}{}", l, inner, r));
                }
            }

            result
        }

        generate(n, n, &pairs)
    }
}
