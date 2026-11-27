use std::collections::{HashMap, HashSet, VecDeque};
use std::hash::Hash;

pub fn find_connected_components<T: Eq + Hash + Clone>(
    adjacency_list: &HashMap<T, Vec<T>>,
) -> Vec<HashSet<T>> {
    let mut visited = HashSet::new();
    let mut components = Vec::new();

    for start in adjacency_list.keys() {
        if !visited.insert(start.clone()) {
            continue;
        }

        let mut component = HashSet::new();
        let mut queue = VecDeque::new();
        queue.push_back(start.clone());

        while let Some(node) = queue.pop_front() {
            if let Some(neighbors) = adjacency_list.get(&node) {
                for neighbor in neighbors {
                    if visited.insert(neighbor.clone()) {
                        queue.push_back(neighbor.clone());
                    }
                }
            }
            component.insert(node);
        }

        components.push(component);
    }

    components
}
