impl Solution {
    /// @param instructions G/L/R commands
    /// @return            true iff the path is bounded
    pub fn is_robot_bounded(instructions: String) -> bool {
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let (mut x, mut y) = (0i32, 0i32);
        let mut dir = 0usize;                 // 0=N 1=E 2=S 3=W

        for c in instructions.chars() {
            match c {
                'G' => { x += dirs[dir].0; y += dirs[dir].1; }
                'L' => dir = (dir + 3) % 4,
                _ => dir = (dir + 1) % 4,
            }
        }

        (x == 0 && y == 0) || dir != 0
    }
}
