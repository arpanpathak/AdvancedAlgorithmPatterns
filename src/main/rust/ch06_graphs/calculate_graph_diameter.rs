use std::collections::{HashMap, VecDeque};

pub fn compute_graph_diameter(graph: &HashMap<i32, Vec<i32>>) -> i32 {
    if graph.is_empty() {
        return 0;
    }

    let mut diameter = 0;

    for &start_node in graph.keys() {
        let mut distances = HashMap::new();
        let mut queue = VecDeque::new();

        distances.insert(start_node, 0);
        queue.push_back(start_node);

        let mut max_dist = 0;

        while let Some(u) = queue.pop_front() {
            let Some(&dist_u) = distances.get(&u) else {
                continue;
            };
            let Some(neighbors) = graph.get(&u) else {
                continue;
            };

            for &v in neighbors {
                if distances.contains_key(&v) {
                    continue;
                }

                let next_dist = dist_u + 1;
                distances.insert(v, next_dist);
                max_dist = max_dist.max(next_dist);
                queue.push_back(v);
            }
        }

        diameter = diameter.max(max_dist);
    }

    diameter
}
