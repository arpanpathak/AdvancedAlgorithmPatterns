use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};

pub struct PrimsGraph {
    graph: HashMap<i32, Vec<(i32, i32)>>,
}

impl PrimsGraph {
    pub fn new() -> Self {
        Self {
            graph: HashMap::new(),
        }
    }

    pub fn add_edge(&mut self, source: i32, dest: i32, weight: i32) {
        self.graph.entry(source).or_default().push((dest, weight));
        self.graph.entry(dest).or_default().push((source, weight));
    }

    pub fn prims_algorithm(&self, start_vertex: i32) -> i32 {
        let mut min_heap: BinaryHeap<Reverse<(i32, i32)>> = BinaryHeap::new();
        let mut in_mst = HashSet::new();
        let mut total_weight = 0;

        min_heap.push(Reverse((0, start_vertex)));

        while let Some(Reverse((weight, dest))) = min_heap.pop() {
            if !in_mst.insert(dest) {
                continue;
            }

            total_weight += weight;

            let Some(neighbors) = self.graph.get(&dest) else {
                continue;
            };

            for &(next_dest, next_weight) in neighbors {
                if !in_mst.contains(&next_dest) {
                    min_heap.push(Reverse((next_weight, next_dest)));
                }
            }
        }

        if in_mst.len() == self.graph.len() {
            total_weight
        } else {
            -1
        }
    }
}
