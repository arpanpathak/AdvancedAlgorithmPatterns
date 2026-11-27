use std::collections::{HashMap, HashSet, VecDeque};

impl Solution {
    /// @param equations pairs defining ratios
    /// @param values    a / b = values[i]
    /// @param queries   x / y to evaluate
    /// @return          answers, -1.0 if undeterminable
    pub fn calc_equation(equations: Vec<Vec<String>>, values: Vec<f64>,
                         queries: Vec<Vec<String>>) -> Vec<f64> {
        let mut graph: HashMap<&str, HashMap<&str, f64>> = HashMap::new();

        for (i, e) in equations.iter().enumerate() {
            graph.entry(&e[0]).or_default().insert(&e[1], values[i]);
            graph.entry(&e[1]).or_default().insert(&e[0], 1.0 / values[i]);
        }

        fn bfs(graph: &HashMap<&str, HashMap<&str, f64>>, start: &str, target: &str) -> f64 {
            if !graph.contains_key(start) || !graph.contains_key(target) { return -1.0; }
            if start == target { return 1.0; }

            let mut q: VecDeque<(&str, f64)> = VecDeque::new();
            q.push_back((start, 1.0));
            let mut visited: HashSet<&str> = HashSet::new();
            visited.insert(start);

            while let Some((node, product)) = q.pop_front() {
                if node == target { return product; }
                if let Some(neighbors) = graph.get(node) {
                    for (nxt, weight) in neighbors {
                        if visited.insert(nxt) {
                            q.push_back((nxt, product * weight));
                        }
                    }
                }
            }
            -1.0
        }

        queries.iter().map(|q| bfs(&graph, &q[0], &q[1])).collect()
    }
}
