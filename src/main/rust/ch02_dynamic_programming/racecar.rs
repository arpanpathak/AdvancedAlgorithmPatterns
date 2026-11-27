use std::collections::HashMap;

impl Solution {
    /// @param target target position
    /// @return       min instructions (A/R) to reach it
    pub fn racecar(target: i32) -> i32 {
        fn dfs(pos: i32, speed: i32, target: i32,
               memo: &mut HashMap<(i32, i32), i32>) -> i32 {
            if pos == target { return 0; }
            if pos < -10000 || pos > 10000 { return i32::MAX; }
            if let Some(&v) = memo.get(&(pos, speed)) { return v; }

            let rs = if speed > 0 { -1 } else { 1 };
            let result = 1 + dfs(pos + speed, speed * 2, target, memo)
                .min(dfs(pos, rs, target, memo));
            memo.insert((pos, speed), result);
            result
        }

        dfs(0, 1, target, &mut HashMap::new())
    }
}
