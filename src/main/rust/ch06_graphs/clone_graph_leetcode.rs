// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param node an original graph node (any node of the graph)
    /// @return     the deep copy of the graph
    pub fn clone_graph(node: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        let mut clones: HashMap<*const RefCell<Node>, Rc<RefCell<Node>>> = HashMap::new();

        fn dfs(
            node: Option<Rc<RefCell<Node>>>,
            clones: &mut HashMap<*const RefCell<Node>, Rc<RefCell<Node>>>,
        ) -> Option<Rc<RefCell<Node>>> {
            let original = node?;
            let raw = Rc::as_ptr(&original);
            if let Some(clone) = clones.get(&raw) {
                return Some(clone.clone());
            }

            let clone = Rc::new(RefCell::new(Node::new(original.borrow().val)));
            clones.insert(raw, clone.clone());    // register before recursing (breaks cycles)

            let neighbors = original.borrow().neighbors.clone();

            for neighbor in neighbors {
                if let Some(cloned_neighbor) = dfs(neighbor, clones) {
                    clone.borrow_mut().neighbors.push(cloned_neighbor);
                }
            }
            Some(clone)
        }

        dfs(node, &mut clones)
    }
}
