use std::collections::HashMap;

impl Solution {
    pub fn valid_arrangement(pairs: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let mut graph: HashMap<i32, Vec<i32>> = HashMap::with_capacity(pairs.len());
        let mut degree: HashMap<i32, i32> = HashMap::with_capacity(pairs.len());

        for pair in &pairs {
            let (u, v) = (pair[0], pair[1]);
            graph.entry(u).or_default().push(v);
            *degree.entry(u).or_insert(0) += 1;
            *degree.entry(v).or_insert(0) -= 1;
        }

        let start = degree
            .iter()
            .find_map(|(&node, &diff)| (diff == 1).then_some(node))
            .unwrap_or_else(|| pairs.first().map_or(0, |p| p[0]));

        let mut stack = vec![start];
        let mut itinerary = Vec::with_capacity(pairs.len() + 1);

        while let Some(&current) = stack.last() {
            let next = graph.get_mut(&current).and_then(Vec::pop);
            if let Some(target) = next {
                stack.push(target);
            } else if let Some(done) = stack.pop() {
                itinerary.push(done);
            }
        }

        let mut result = Vec::with_capacity(pairs.len());

        for pair in itinerary.windows(2).rev() {
            result.push(vec![pair[1], pair[0]]);
        }

        result
    }
}
