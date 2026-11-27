// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Codec {
    /// @param root the root of the binary tree
    /// @return     pre-order string with "null" sentinels for missing children
    pub fn serialize(&self, root: Option<Rc<RefCell<TreeNode>>>) -> String {
        let mut parts = Vec::new();
        Self::dfs(&root, &mut parts);
        parts.join(",")
    }

    fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, parts: &mut Vec<String>) {
        let Some(n) = node else {
            parts.push("null".to_string());
            return;
        };
        let borrowed = n.borrow();
        parts.push(borrowed.val.to_string());
        Self::dfs(&borrowed.left, parts);
        Self::dfs(&borrowed.right, parts);
    }

    /// @param data the string produced by serialize
    /// @return     the reconstructed tree root
    pub fn deserialize(&self, data: String) -> Option<Rc<RefCell<TreeNode>>> {
        let mut tokens: VecDeque<String> = data.split(',').map(str::to_string).collect();
        Self::build(&mut tokens)
    }

    fn build(tokens: &mut VecDeque<String>) -> Option<Rc<RefCell<TreeNode>>> {
        let token = tokens.pop_front()?;
        if token == "null" || token.is_empty() {
            return None;
        }
        let node = Rc::new(RefCell::new(TreeNode::new(token.parse().ok()?)));
        node.borrow_mut().left = Self::build(tokens);
        node.borrow_mut().right = Self::build(tokens);
        Some(node)
    }
}
