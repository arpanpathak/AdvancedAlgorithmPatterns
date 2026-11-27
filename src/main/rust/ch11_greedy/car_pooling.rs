impl Solution {
    /// @param trips    [passengers, from, to]
    /// @param capacity seat count
    /// @return         true iff all trips fit
    pub fn car_pooling(trips: Vec<Vec<i32>>, capacity: i32) -> bool {
        let mut diff = [0_i32; 1001];

        for trip in &trips {
            diff[trip[1] as usize] += trip[0];
            diff[trip[2] as usize] -= trip[0];
        }

        let mut on_board = 0;

        for delta in diff {
            on_board += delta;
            if on_board > capacity {
                return false;
            }
        }

        true
    }
}
