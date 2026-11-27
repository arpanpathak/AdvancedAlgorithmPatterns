impl Solution {
    /// @param mass      starting mass
    /// @param asteroids asteroid masses
    /// @return          true iff all can be destroyed
    pub fn asteroids_destroyed(mass: i32, mut asteroids: Vec<i32>) -> bool {
        let mut current = mass as i64;
        asteroids.sort_unstable();

        for a in asteroids {
            if a as i64 > current {
                return false;
            }
            current += a as i64;
        }

        true
    }
}
