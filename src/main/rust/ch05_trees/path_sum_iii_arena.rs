// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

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
    fn path_sum(&self, root: Option<NodeIndex>, target_sum: i32) -> i32 {
        let mut prefix = HashMap::from([(0_i64, 1_i32)]);
        self.dfs(root, 0, target_sum as i64, &mut prefix)
    }

    fn dfs(
        &self,
        node: Option<NodeIndex>,
        current_sum: i64,
        target: i64,
        prefix: &mut HashMap<i64, i32>,
    ) -> i32 {
        let Some(idx) = node else { return 0; };
        let current = &self.nodes[idx];

        let next_sum = current_sum + current.val as i64;
        let mut count = *prefix.get(&(next_sum - target)).unwrap_or(&0);

        *prefix.entry(next_sum).or_insert(0) += 1;
        count += self.dfs(current.left, next_sum, target, prefix);
        count += self.dfs(current.right, next_sum, target, prefix);
        if let Some(entry) = prefix.get_mut(&next_sum) {
            *entry -= 1;
        }

        count
    }
}
