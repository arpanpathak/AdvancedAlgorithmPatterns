impl Solution {
    /// @param target   destination distance
    /// @param position position[i] of car i
    /// @param speed    speed[i] of car i
    /// @return         number of fleets reaching the target
    pub fn car_fleet(target: i32, position: Vec<i32>, speed: Vec<i32>) -> i32 {
        let mut cars: Vec<(i32, f64)> = position
            .into_iter()
            .zip(speed)
            .map(|(p, s)| (p, (target - p) as f64 / s as f64))
            .collect();
        cars.sort_unstable_by(|a, b| b.0.cmp(&a.0));

        let mut fleets = 0;
        let mut slowest = 0.0_f64;

        for (_, eta) in cars {
            if eta > slowest {
                fleets += 1;
                slowest = eta;
            }
        }

        fleets
    }
}
