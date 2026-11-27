impl Solution {
    /// @param logs [birth, death] pairs
    /// @return     earliest peak-population year
    pub fn maximum_population(logs: Vec<Vec<i32>>) -> i32 {
        let mut delta = vec![0i32; 2051];

        for log in &logs {
            delta[log[0] as usize] += 1;
            delta[log[1] as usize] -= 1;
        }

        let (mut population, mut best, mut year) = (0, 0, 1950);

        for y in 1950..=2050 {
            population += delta[y as usize];
            if population > best { best = population; year = y; }
        }

        year
    }
}
