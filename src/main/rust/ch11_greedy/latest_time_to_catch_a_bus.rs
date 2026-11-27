impl Solution {
    /// @param buses      bus times
    /// @param passengers passenger times
    /// @param capacity   seats per bus
    /// @return           latest catch time
    pub fn latest_time_catch_the_bus(
        mut buses: Vec<i32>,
        mut passengers: Vec<i32>,
        capacity: i32,
    ) -> i32 {
        buses.sort_unstable();
        passengers.sort_unstable();

        let (mut idx, mut count) = (0usize, 0);

        for &bus in &buses {
            count = 0;

            while idx < passengers.len() && count < capacity && passengers[idx] <= bus {
                idx += 1;
                count += 1;
            }
        }

        let mut latest = if count < capacity {
            buses.last().map_or(0, |&v| v)
        } else {
            passengers[idx - 1]
        };

        while idx > 0 && passengers[idx - 1] == latest {
            latest -= 1;
            idx -= 1;
        }

        latest
    }
}
