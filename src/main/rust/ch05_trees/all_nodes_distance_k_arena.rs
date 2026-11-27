// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    /// Returns the values of all nodes at distance `k` from `target`.
    pub fn distance_k(&self, root: Option<NodeIndex>, target: NodeIndex, k: usize) -> Vec<i32> {
        let mut parent = vec![None; self.nodes.len()];
        self.build_parents(root, None, &mut parent);

        let mut visited = vec![false; self.nodes.len()];
        let mut result = Vec::new();
        self.collect(Some(target), k, &parent, &mut visited, &mut result);
        result
    }

    fn build_parents(
        &self,
        node: Option<NodeIndex>,
        par: Option<NodeIndex>,
        parent: &mut [Option<NodeIndex>],
    ) {
        let Some(idx) = node else { return };
        parent[idx] = par;
        self.build_parents(self.nodes[idx].left, Some(idx), parent);
        self.build_parents(self.nodes[idx].right, Some(idx), parent);
    }

    fn collect(
        &self,
        node: Option<NodeIndex>,
        depth: usize,
        parent: &[Option<NodeIndex>],
        visited: &mut [bool],
        result: &mut Vec<i32>,
    ) {
        let Some(idx) = node else { return };
        if visited[idx] {
            return;
        }
        visited[idx] = true;

        if depth == 0 {
            result.push(self.nodes[idx].val);
            return;
        }

        self.collect(self.nodes[idx].left, depth - 1, parent, visited, result);
        self.collect(self.nodes[idx].right, depth - 1, parent, visited, result);
        self.collect(parent[idx], depth - 1, parent, visited, result);
    }
}
