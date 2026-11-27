// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

pub struct Node {
    pub val: i32,
    pub children: Vec<Rc<RefCell<Node>>>,
}

impl Node {
    pub fn new(val: i32) -> Self {
        Self { val, children: Vec::new() }
    }
}

struct Codec;

impl Codec {
    fn serialize(&self, root: Option<Rc<RefCell<Node>>>) -> String {
        fn dfs(node: &Rc<RefCell<Node>>, parts: &mut Vec<String>) {
            let n = node.borrow();
            parts.push(format!("{}:{}", n.val, n.children.len()));

            for child in &n.children {
                dfs(child, parts);
            }
        }

        let Some(root_node) = root else {
            return String::new();
        };
        let mut parts = Vec::new();
        dfs(&root_node, &mut parts);
        parts.join(",")
    }

    fn deserialize(&self, data: String) -> Option<Rc<RefCell<Node>>> {
        fn parse(tokens: &[&str], cursor: &mut usize) -> Option<Rc<RefCell<Node>>> {
            let token = *tokens.get(*cursor)?;
            *cursor += 1;

            let (val_str, count_str) = token.split_once(':')?;
            let val = val_str.parse::<i32>().ok()?;
            let count = count_str.parse::<usize>().ok()?;

            let node = Rc::new(RefCell::new(Node::new(val)));

            for _ in 0..count {
                if let Some(child) = parse(tokens, cursor) {
                    node.borrow_mut().children.push(child);
                }
            }
            Some(node)
        }

        if data.is_empty() {
            return None;
        }
        let tokens: Vec<&str> = data.split(',').collect();
        let mut cursor = 0;
        parse(&tokens, &mut cursor)
    }
}
