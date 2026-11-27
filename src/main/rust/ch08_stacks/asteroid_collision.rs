impl Solution {
    /// @param asteroids signed asteroid sizes
    /// @return          survivors after all collisions
    pub fn asteroid_collision(asteroids: Vec<i32>) -> Vec<i32> {
        let mut stack: Vec<i32> = Vec::new();

        for a in asteroids {
            if a > 0 {
                stack.push(a);
                continue;
            }

            while stack.last().is_some_and(|&top| top > 0 && top < -a) {
                stack.pop(); // the right-mover is destroyed
            }

            match stack.last() {
                Some(&top) if top == -a => { stack.pop(); } // both are destroyed
                Some(&top) if top > 0 => {}                 // the left-mover is destroyed
                _ => stack.push(a),                         // the left-mover survives
            }
        }

        stack
    }
}
