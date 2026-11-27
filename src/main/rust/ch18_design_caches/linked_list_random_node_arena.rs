// Idiomatic Rust (Arena / Simplified)
use rand::Rng;

type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct LinkedListRandomNode {
    nodes: Vec<Node>,
    head: Option<NodeIndex>,
}

impl LinkedListRandomNode {
    fn new(nodes: Vec<Node>, head: Option<NodeIndex>) -> Self {
        Self { nodes, head }
    }

    fn get_random(&self) -> i32 {
        let mut rng = rand::thread_rng();
        let mut count = 0;
        let mut result = 0;
        let mut ptr = self.head;

        while let Some(idx) = ptr {
            count += 1;
            if rng.gen_range(0..count) == 0 {
                result = self.nodes[idx].val;
            }
            ptr = self.nodes[idx].next;
        }

        result
    }
}
