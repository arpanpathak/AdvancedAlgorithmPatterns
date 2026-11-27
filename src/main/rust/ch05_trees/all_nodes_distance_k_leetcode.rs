// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::{HashMap, HashSet};
use std::rc::Rc;

impl Solution {
    /// @param root   tree root
    /// @param target the center node
    /// @param k      target distance
    /// @return       values of nodes at distance k from target
    pub fn distance_k(
        root: Option<Rc<RefCell<TreeNode>>>,
        target: Option<Rc<RefCell<TreeNode>>>,
        k: i32,
    ) -> Vec<i32> {
        type Link = Option<Rc<RefCell<TreeNode>>>;

        fn build(node: Link, par: Link, parent: &mut HashMap<i32, Link>) {
            let Some(n) = node else { return };
            let val = n.borrow().val;
            parent.insert(val, par);
            build(n.borrow().left.clone(), Some(Rc::clone(&n)), parent);
            build(n.borrow().right.clone(), Some(Rc::clone(&n)), parent);
        }

        fn collect(
            node: Link,
            depth: i32,
            parent: &HashMap<i32, Link>,
            visited: &mut HashSet<i32>,
            result: &mut Vec<i32>,
        ) {
            let Some(n) = node else { return };
            let val = n.borrow().val;
            if !visited.insert(val) {
                return;
            }

            if depth == 0 {
                result.push(val);
                return;
            }

            collect(n.borrow().left.clone(), depth - 1, parent, visited, result);
            collect(n.borrow().right.clone(), depth - 1, parent, visited, result);
            if let Some(par) = parent.get(&val) {
                collect(par.clone(), depth - 1, parent, visited, result);
            }
        }

        let mut parent = HashMap::new();
        build(root, None, &mut parent);

        let mut result = Vec::new();
        collect(target, k, &parent, &mut HashSet::new(), &mut result);
        result
    }
}
