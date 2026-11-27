impl Solution {
    /// @param nested_list nested integers
    /// @return            depth-weighted sum
    pub fn depth_sum(nested_list: Vec<NestedInteger>) -> i32 {
        fn dfs(nested: &[NestedInteger], depth: i32) -> i32 {
            nested
                .iter()
                .map(|e| {
                    if e.is_integer() {
                        e.get_integer() * depth
                    } else {
                        dfs(&e.get_list(), depth + 1)
                    }
                })
                .sum()
        }
        dfs(&nested_list, 1)
    }
}
