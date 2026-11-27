impl Solution {
    /// @param arr four digits
    /// @return    largest valid HH:MM or ""
    pub fn largest_time_from_digits(arr: Vec<i32>) -> String {
        let mut best = String::new();
        let mut used = vec![false; 4];

        fn backtrack(arr: &Vec<i32>, used: &mut Vec<bool>, cur: &mut String, best: &mut String) {
            if cur.len() == 4 {
                let h: i32 = cur[0..2].parse().unwrap();
                let m: i32 = cur[2..4].parse().unwrap();

                if h <= 23 && m <= 59 && cur > best {
                    *best = cur.clone();
                }

                return;
            }

            for i in 0..4 {
                if !used[i] {
                    used[i] = true;
                    let d = arr[i].to_string();
                    cur.push_str(&d);
                    backtrack(arr, used, cur, best);
                    cur.truncate(cur.len() - 1);
                    used[i] = false;
                }
            }
        }

        backtrack(&arr, &mut used, &mut String::new(), &mut best);
        best
    }
}
