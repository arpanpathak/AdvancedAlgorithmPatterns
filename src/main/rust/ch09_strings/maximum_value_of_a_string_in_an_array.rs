impl Solution {
    pub fn maximum_value(strs: Vec<String>) -> i32 {
        let mut max_val = 0;

        for s in &strs {
            let val = match s.parse::<i32>() {
                Ok(num) => num,
                Err(_) => s.len() as i32,
            };
            max_val = max_val.max(val);
        }

        max_val
    }
}
