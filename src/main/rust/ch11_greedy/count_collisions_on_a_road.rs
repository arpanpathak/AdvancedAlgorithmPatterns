impl Solution {
    /// @param directions car directions (R, L, S)
    /// @return           number of colliding cars
    pub fn count_collisions(directions: String) -> i32 {
        directions
            .trim_start_matches('L')
            .trim_end_matches('R')
            .bytes()
            .filter(|&b| b != b'S')
            .count() as i32
    }
}
