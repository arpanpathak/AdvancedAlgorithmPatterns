use std::collections::BinaryHeap;

impl Solution {
    /// @param target      destination distance
    /// @param start_fuel  initial fuel
    /// @param stations    stations[i] = [position, fuel]
    /// @return            minimum refueling stops, or -1 if unreachable
    pub fn min_refuel_stops(target: i32, start_fuel: i32, stations: Vec<Vec<i32>>) -> i32 {
        let mut max_heap = BinaryHeap::new();
        let (mut fuel, mut stops, mut i) = (start_fuel, 0, 0);

        while fuel < target {
            while i < stations.len() && stations[i][0] <= fuel {
                max_heap.push(stations[i][1]);
                i += 1;
            }
            let Some(best_fuel) = max_heap.pop() else {
                return -1;
            };
            fuel += best_fuel;
            stops += 1;
        }

        stops
    }
}
