use std::collections::{HashMap, HashSet, VecDeque};

impl Solution {
    /// @param routes bus -> stops
    /// @param source start stop
    /// @param target target stop
    /// @return      fewest buses, or -1
    pub fn num_buses_to_destination(routes: Vec<Vec<i32>>, source: i32, target: i32) -> i32 {
        if source == target { return 0; }

        let mut graph: HashMap<i32, Vec<usize>> = HashMap::new();   // stop -> buses

        for (bus, stops) in routes.iter().enumerate() {
            for &stop in stops { graph.entry(stop).or_default().push(bus); }
        }

        let mut queue = VecDeque::new();
        let mut visited_buses = HashSet::new();
        let mut visited_stops = HashSet::new();
        queue.push_back((source, 0));
        visited_stops.insert(source);

        while let Some((stop, count)) = queue.pop_front() {
            if stop == target { return count; }

            if let Some(buses) = graph.get(&stop) {
                for &bus in buses {
                    if visited_buses.insert(bus) {                  // first ride of this bus
                        for &s in &routes[bus] {
                            if visited_stops.insert(s) {
                                queue.push_back((s, count + 1));
                            }
                        }
                    }
                }
            }
        }
        -1
    }
}
