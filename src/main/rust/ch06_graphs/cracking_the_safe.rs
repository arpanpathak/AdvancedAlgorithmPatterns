use std::collections::HashSet;

impl Solution {
    /// @param n password length
    /// @param k digit count
    /// @return  shortest string with every password
    pub fn crack_safe(n: i32, k: i32) -> String {
        let n = n as usize;
        let k = k as usize;
        let mut visited: HashSet<String> = HashSet::new();
        let mut result = String::new();

        fn dfs(prefix: String, k: usize, visited: &mut HashSet<String>, result: &mut String) {
            for i in 0..k {
                let next = format!("{}{}", prefix, i);

                if visited.insert(next.clone()) {
                    dfs(next[1..].to_string(), k, visited, result);
                    result.push(char::from_digit(i as u32, 10).unwrap());
                }
            }
        }

        let start = "0".repeat(n - 1);
        dfs(start.clone(), k, &mut visited, &mut result);
        result + &start
    }
}
