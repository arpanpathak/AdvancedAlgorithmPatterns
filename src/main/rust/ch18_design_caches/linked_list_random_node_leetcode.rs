// LeetCode Rust Signature
use rand::Rng;

struct Solution {
    head: Option<Box<ListNode>>,
}

impl Solution {
    fn new(head: Option<Box<ListNode>>) -> Self { Self { head } }

    /// @return a uniformly random node value
    fn get_random(&self) -> i32 {
        let mut count = 0;
        let mut result = 0;
        let mut ptr = &self.head;

        while let Some(node) = ptr {
            count += 1;
            if rand::thread_rng().gen_range(0..count) == 0 { result = node.val; }
            ptr = &node.next;
        }

        result
    }
}
