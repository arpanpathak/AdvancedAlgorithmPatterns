// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct SubtreeInfo {
    is_bst: bool,
    sum: i32,
    min_val: i32,
    max_val: i32,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    pub fn max_sum_bst(&self, root: Option<NodeIndex>) -> i32 {
        let mut max_sum = 0;
        self.dfs(root, &mut max_sum);
        max_sum
    }

    fn dfs(&self, node: Option<NodeIndex>, max_sum: &mut i32) -> SubtreeInfo {
        let Some(idx) = node else {
            return SubtreeInfo {
                is_bst: true,
                sum: 0,
                min_val: i32::MAX,
                max_val: i32::MIN,
            };
        };

        let left = self.dfs(self.nodes[idx].left, max_sum);
        let right = self.dfs(self.nodes[idx].right, max_sum);
        let val = self.nodes[idx].val;

        if left.is_bst && right.is_bst && val > left.max_val && val < right.min_val {
            let sum = val + left.sum + right.sum;
            *max_sum = (*max_sum).max(sum);
            return SubtreeInfo {
                is_bst: true,
                sum,
                min_val: val.min(left.min_val),
                max_val: val.max(right.max_val),
            };
        }

        SubtreeInfo {
            is_bst: false,
            sum: 0,
            min_val: 0,
            max_val: 0,
        }
    }
}
