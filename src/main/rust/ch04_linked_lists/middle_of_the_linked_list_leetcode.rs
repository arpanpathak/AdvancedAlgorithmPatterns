// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     the middle node
    pub fn middle_node(mut head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut len = 0;
        let mut curr = head.as_ref();

        while let Some(node) = curr {
            len += 1;
            curr = node.next.as_ref();
        }

        for _ in 0..(len / 2) {
            head = head.unwrap().next;
        }

        head
    }
}
