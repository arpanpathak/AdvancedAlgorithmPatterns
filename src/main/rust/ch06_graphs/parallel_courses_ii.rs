use std::collections::HashMap;

impl Solution {
    /// @param n            course count
    /// @param dependencies prerequisite pairs
    /// @param k            semester cap
    /// @return             min semesters
    pub fn min_number_of_semesters(n: i32, dependencies: Vec<Vec<i32>>, k: i32) -> i32 {
        let n = n as usize;
        let mut prereqs = vec![0u32; n];

        for d in dependencies {
            prereqs[d[1] as usize - 1] |= 1 << (d[0] - 1);
        }

        let all = (1u32 << n) - 1;
        let mut memo: HashMap<u32, i32> = HashMap::new();

        fn solve(finished: u32, prereqs: &Vec<u32>, k: usize, n: usize,
                 all: u32, memo: &mut HashMap<u32, i32>) -> i32 {
            if finished == all { return 0; }
            if let Some(&v) = memo.get(&finished) { return v; }

            let mut available = 0u32;

            for i in 0..n {
                if finished & (1 << i) == 0 && finished & prereqs[i] == prereqs[i] {
                    available |= 1 << i;
                }
            }

            let result = if available.count_ones() as usize <= k {
                1 + solve(finished | available, prereqs, k, n, all, memo)
            } else {
                let mut best = i32::MAX;
                let mut sub = available;

                while sub > 0 {
                    if sub.count_ones() as usize <= k {
                        best = best.min(1 + solve(finished | sub, prereqs, k, n, all, memo));
                    }
                    sub = (sub - 1) & available;
                }

                best
            };
            memo.insert(finished, result);
            result
        }

        solve(0, &prereqs, k as usize, n, all, &mut memo)
    }
}
