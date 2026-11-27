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
    pub fn max_path_sum(&self, root: Option<NodeIndex>) -> i32 {
        let mut ans = i32::MIN;
        self.dfs(root, &mut ans);
        ans
    }

    fn dfs(&self, node: Option<NodeIndex>, ans: &mut i32) -> i32 {
        let Some(idx) = node else {
            return 0;
        };

        let n = &self.nodes[idx];
        let left = self.dfs(n.left, ans);
        let right = self.dfs(n.right, ans);

        let current_max = (left.max(right) + n.val).max(n.val);
        let max_so_far = current_max.max(left + right + n.val);
        *ans = (*ans).max(max_so_far);

        current_max
    }
}
