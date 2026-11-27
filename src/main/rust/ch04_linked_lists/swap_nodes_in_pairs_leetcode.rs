// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     head with adjacent pairs swapped
    pub fn swap_pairs(head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode { val: 0, next: head });
        let mut prev = &mut dummy;

        while let Some(mut n1) = prev.next.take() {
            if let Some(mut n2) = n1.next.take() {
                n1.next = n2.next.take();
                n2.next = Some(n1);
                prev.next = Some(n2);
                prev = prev.next.as_mut().unwrap().next.as_mut().unwrap();
            } else {
                prev.next = Some(n1);
                break;
            }
        }
        dummy.next
    }
}
