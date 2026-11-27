use std::collections::HashMap;

impl Solution {
    /// @param piles stone piles
    /// @return     true iff the first player can win
    pub fn stone_game(piles: Vec<i32>) -> bool {
        fn solve(piles: &[i32], i: usize, j: usize, memo: &mut HashMap<(usize, usize), i32>) -> i32 {
            if i == j { return piles[i]; }
            if let Some(&v) = memo.get(&(i, j)) { return v; }

            let result = (piles[i] - solve(piles, i + 1, j, memo))
                .max(piles[j] - solve(piles, i, j - 1, memo));
            memo.insert((i, j), result);
            result
        }

        solve(&piles, 0, piles.len() - 1, &mut HashMap::new()) > 0
    }
}
