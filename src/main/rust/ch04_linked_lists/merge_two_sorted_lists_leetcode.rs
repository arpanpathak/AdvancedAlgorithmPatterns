// LeetCode Rust Signature
impl Solution {
    /// @param list1 head of the first sorted list
    /// @param list2 head of the second sorted list
    /// @return      head of the merged sorted list
    pub fn merge_two_lists(
        list1: Option<Box<ListNode>>,
        list2: Option<Box<ListNode>>,
    ) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode::new(0));
        let mut tail = &mut dummy;

        let (mut a, mut b) = (list1, list2);

        while a.is_some() && b.is_some() {
            if a.as_ref().unwrap().val <= b.as_ref().unwrap().val {
                tail.next = a;
                a = tail.next.as_mut().unwrap().next.take();
            } else {
                tail.next = b;
                b = tail.next.as_mut().unwrap().next.take();
            }
            tail = tail.next.as_mut().unwrap();
        }
        tail.next = a.or(b);
        dummy.next
    }
}
