// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
    random: Option<NodeIndex>,
}

struct RandomListArena {
    nodes: Vec<Node>,
}

impl RandomListArena {
    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None, random: None });
        idx
    }

    fn copy_random_list(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let head_idx = head?;
        let mut map: HashMap<NodeIndex, NodeIndex> = HashMap::new();

        // Pass 1: allocate a clone for every reachable node
        let mut cur = Some(head_idx);

        while let Some(idx) = cur {
            let val = self.nodes[idx].val;
            let clone_idx = self.alloc(val);
            map.insert(idx, clone_idx);
            cur = self.nodes[idx].next;
        }

        // Pass 2: wire next and random indices through the map
        cur = Some(head_idx);

        while let Some(idx) = cur {
            let clone_idx = map[&idx];
            let next_clone = self.nodes[idx].next.and_then(|n| map.get(&n).map(|&v| v));
            let rand_clone = self.nodes[idx].random.and_then(|r| map.get(&r).map(|&v| v));

            self.nodes[clone_idx].next = next_clone;
            self.nodes[clone_idx].random = rand_clone;
            cur = self.nodes[idx].next;
        }

        map.get(&head_idx).map(|&v| v)
    }
}
