// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @param k    rotations
    /// @return     rotated list head
    pub fn rotate_right(mut head: Option<Box<ListNode>>, k: i32) -> Option<Box<ListNode>> {
        let mut len = 0;
        let mut cur = head.as_ref();

        while let Some(node) = cur {
            len += 1;
            cur = node.next.as_ref();
        }
        if len <= 1 {
            return head;
        }

        let rotations = (k as usize) % len;
        if rotations == 0 {
            return head;
        }

        let mut split = &mut head;

        for _ in 1..(len - rotations) {
            split = &mut split.as_mut().unwrap().next;
        }
        let mut new_head = split.as_mut().unwrap().next.take();

        let mut tail = &mut new_head;

        while let Some(node) = tail {
            if node.next.is_none() {
                node.next = head;
                break;
            }
            tail = &mut node.next;
        }

        new_head
    }
}
