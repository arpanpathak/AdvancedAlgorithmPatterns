// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root        tree root
    /// @param start_value start node value
    /// @param dest_value  destination node value
    /// @return            U/L/R directions
    pub fn get_directions(
        root: Option<Rc<RefCell<TreeNode>>>,
        start_value: i32,
        dest_value: i32,
    ) -> String {
        fn find_node(
            node: &Option<Rc<RefCell<TreeNode>>>,
            key: i32,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            let n = node.as_ref()?;
            if n.borrow().val == key {
                return Some(Rc::clone(n));
            }
            find_node(&n.borrow().left, key).or_else(|| find_node(&n.borrow().right, key))
        }

        fn lca(
            node: &Option<Rc<RefCell<TreeNode>>>,
            p: &Option<Rc<RefCell<TreeNode>>>,
            q: &Option<Rc<RefCell<TreeNode>>>,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            let n = node.as_ref()?;
            if p.as_ref().is_some_and(|np| Rc::ptr_eq(n, np))
                || q.as_ref().is_some_and(|nq| Rc::ptr_eq(n, nq))
            {
                return Some(Rc::clone(n));
            }

            let left = lca(&n.borrow().left, p, q);
            let right = lca(&n.borrow().right, p, q);

            match (left, right) {
                (Some(_), Some(_)) => Some(Rc::clone(n)),
                (Some(l), None) => Some(l),
                (_, r) => r,
            }
        }

        fn walk(
            node: &Option<Rc<RefCell<TreeNode>>>,
            target: &Option<Rc<RefCell<TreeNode>>>,
            path: &mut Vec<char>,
            up: bool,
        ) -> bool {
            let Some(n) = node.as_ref() else {
                return false;
            };
            if target.as_ref().is_some_and(|t| Rc::ptr_eq(n, t)) {
                return true;
            }

            if walk(&n.borrow().left, target, path, up) {
                path.push(if up { 'U' } else { 'L' });
                return true;
            }
            if walk(&n.borrow().right, target, path, up) {
                path.push(if up { 'U' } else { 'R' });
                return true;
            }

            false
        }

        let start = find_node(&root, start_value);
        let dest = find_node(&root, dest_value);
        let ancestor = lca(&root, &start, &dest);

        let mut up = Vec::new();
        let mut down = Vec::new();
        walk(&ancestor, &start, &mut up, true);
        walk(&ancestor, &dest, &mut down, false);

        down.reverse();
        up.into_iter().chain(down).collect()
    }
}
