impl Solution {
    /// @param nums non-negative integers
    /// @return     the largest number formed by arranging them, as a string
    pub fn largest_number(nums: Vec<i32>) -> String {
        let mut strs: Vec<String> = nums.iter().map(ToString::to_string).collect();

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        strs.sort_unstable_by(|a, b| format!("{b}{a}").cmp(&format!("{a}{b}")));

        if strs.first().is_some_and(|s| s == "0") {
            return "0".to_string();
        }

        strs.concat()
    }
}
