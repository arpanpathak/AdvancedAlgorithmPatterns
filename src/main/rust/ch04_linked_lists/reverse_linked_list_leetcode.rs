// LeetCode Rust Signature
impl Solution {
    /// @param head the head of the singly linked list
    /// @return     the head of the reversed list
    pub fn reverse_list(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut prev = None;
        let mut cur = head;

        while let Some(mut node) = cur {
            let next = node.next.take();
            node.next = prev;
            prev = Some(node);
            cur = next;
        }

        prev
    }
}
