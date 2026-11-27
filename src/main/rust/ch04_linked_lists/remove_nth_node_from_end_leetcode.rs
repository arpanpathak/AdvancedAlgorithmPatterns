// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @param n    position from the end (1-based)
    /// @return     list without the n-th-from-end node
    pub fn remove_nth_from_end(head: Option<Box<ListNode>>, n: i32) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode { val: 0, next: head });
        let mut len = 0;
        let mut cur = dummy.next.as_ref();

        while let Some(node) = cur {
            len += 1;
            cur = node.next.as_ref();
        }

        let mut slow = &mut dummy;

        for _ in 0..(len - n) {
            slow = slow.next.as_mut().unwrap();
        }
        let next = slow.next.as_mut().unwrap().next.take();
        slow.next = next;
        dummy.next
    }
}
