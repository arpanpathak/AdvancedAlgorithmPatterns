use std::cmp::Ordering;
use std::collections::BinaryHeap;

#[derive(PartialEq, Clone, Copy)]
struct Event<'a> { name: &'a str, weight: i32, key: f64 }

impl<'a> Eq for Event<'a> {}

impl<'a> PartialOrd for Event<'a> { fn partial_cmp(&self, o: &Self) -> Option<Ordering> { Some(self.cmp(o)) } }

impl<'a> Ord for Event<'a> {
    // Rust's BinaryHeap is max; invert so the SMALLEST key sits on top (min-heap behavior)
    fn cmp(&self, o: &Self) -> Ordering { o.key.partial_cmp(&self.key).unwrap() }
}

impl Solution {
    /// @param stream events as (item, weight)
    /// @param k      reservoir size
    /// @return       the sampled items
    pub fn weighted_reservoir_sample<'a>(stream: Vec<(&'a str, i32)>, k: usize) -> Vec<&'a str> {
        let mut reservoir: BinaryHeap<Event<'a>> = BinaryHeap::new();

        for (name, weight) in stream {
            let key = rand::random::<f64>().powf(1.0 / weight as f64);   // K_i = U^(1/w)

            if reservoir.len() < k {
                reservoir.push(Event { name, weight, key });             // fill
            } else if key > reservoir.peek().unwrap().key {              // beat the threshold
                reservoir.pop();                                         // evict the weakest
                reservoir.push(Event { name, weight, key });             // admit
            }
        }

        reservoir.iter().map(|e| e.name).collect()
    }
}
