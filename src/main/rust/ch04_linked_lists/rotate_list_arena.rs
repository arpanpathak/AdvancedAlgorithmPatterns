// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct ListArena {
    nodes: Vec<Node>,
}

impl ListArena {
    fn rotate_right(&mut self, head: Option<NodeIndex>, k: usize) -> Option<NodeIndex> {
        let head_idx = head?;
        let mut length = 1;
        let mut tail = head_idx;

        while let Some(next) = self.nodes[tail].next {
            tail = next;
            length += 1;
        }

        let rotations = k % length;
        if rotations == 0 {
            return Some(head_idx);
        }

        self.nodes[tail].next = Some(head_idx);
        let mut new_tail = head_idx;

        for _ in 1..(length - rotations) {
            new_tail = self.nodes[new_tail].next.unwrap();
        }

        let new_head = self.nodes[new_tail].next;
        self.nodes[new_tail].next = None;
        new_head
    }
}
