use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param words words sorted by the alien alphabet
    /// @return      a valid letter order, or "" if inconsistent
    pub fn alien_order(words: Vec<String>) -> String {
        let mut graph: HashMap<u8, HashSet<u8>> = HashMap::new();
        let mut state: HashMap<u8, u8> = HashMap::new();

        for w in &words {
            for b in w.bytes() { graph.entry(b).or_default(); state.entry(b).or_insert(0); }
        }

        for pair in words.windows(2) {
            let (a, b) = (&pair[0], &pair[1]);
            if a.starts_with(b) && a.len() > b.len() { return String::new(); }  // contradiction
            for (ca, cb) in a.bytes().zip(b.bytes()) {
                if ca != cb { graph.get_mut(&ca).unwrap().insert(cb); break; }
            }
        }

        let mut result: Vec<u8> = Vec::new();
        fn dfs(node: u8, graph: &HashMap<u8, HashSet<u8>>, state: &mut HashMap<u8, u8>,
               result: &mut Vec<u8>) -> bool {
            match state[&node] {
                1 => return false,                 // cycle
                2 => return true,
                _ => {}
            }
            state.insert(node, 1);

            for &nxt in &graph[&node] {
                if !dfs(nxt, graph, state, result) { return false; }
            }
            state.insert(node, 2);
            result.push(node);                     // post-order
            true
        }

        let keys: Vec<u8> = state.keys().map(|&k| k).collect();

        for c in keys {
            if state[&c] == 0 && !dfs(c, &graph, &mut state, &mut result) {
                return String::new();
            }
        }
        result.reverse();                          // reverse the post-order
        String::from_utf8(result).unwrap()
    }
}
