// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    val: i32,
    neighbors: Vec<NodeIndex>,
}

struct GraphArena {
    nodes: Vec<Node>,
}

impl GraphArena {
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let index = self.nodes.len();
        self.nodes.push(Node {
            val,
            neighbors: Vec::new(),
        });
        index
    }

    /// Deep-copies the connected component reachable from `start` into a new arena.
    fn clone_from(&self, start: Option<NodeIndex>) -> (Self, Option<NodeIndex>) {
        let Some(root) = start else {
            return (Self::new(), None);
        };

        let mut target = Self::new();
        let mut clones: HashMap<NodeIndex, NodeIndex> = HashMap::new();
        let cloned_root = self.dfs_clone(root, &mut target, &mut clones);
        (target, Some(cloned_root))
    }

    fn dfs_clone(
        &self,
        original: NodeIndex,
        target: &mut Self,
        clones: &mut HashMap<NodeIndex, NodeIndex>,
    ) -> NodeIndex {
        if let Some(&cloned_idx) = clones.get(&original) {
            return cloned_idx;
        }

        // Register before recursing to break cycles.
        let cloned_idx = target.alloc(self.nodes[original].val);
        clones.insert(original, cloned_idx);

        for &neighbor in &self.nodes[original].neighbors {
            let cloned_neighbor = self.dfs_clone(neighbor, target, clones);
            target.nodes[cloned_idx].neighbors.push(cloned_neighbor);
        }

        cloned_idx
    }
}
