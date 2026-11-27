impl Solution {
    /// @param path absolute path
    /// @return     canonical path
    pub fn simplify_path(path: String) -> String {
        let mut stack: Vec<&str> = Vec::new();

        for token in path.split('/') {
            match token {
                "" | "." => {}
                ".." => {
                    stack.pop();
                }
                _ => stack.push(token),
            }
        }

        format!("/{}", stack.join("/"))
    }
}
