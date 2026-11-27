// LeetCode Rust Signature
impl Solution {
    /// @param l1 first number (reversed digits)
    /// @param l2 second number (reversed digits)
    /// @return   the sum (reversed digits)
    pub fn add_two_numbers(
        l1: Option<Box<ListNode>>,
        l2: Option<Box<ListNode>>,
    ) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode::new(0));
        let mut tail = &mut dummy;
        let (mut n1, mut n2) = (l1, l2);
        let mut carry = 0;

        while n1.is_some() || n2.is_some() || carry > 0 {
            let v1 = n1.as_ref().map_or(0, |n| n.val);
            let v2 = n2.as_ref().map_or(0, |n| n.val);
            let sum = v1 + v2 + carry;

            tail.next = Some(Box::new(ListNode::new(sum % 10)));
            tail = tail.next.as_mut().unwrap();
            carry = sum / 10;

            n1 = n1.and_then(|n| n.next);
            n2 = n2.and_then(|n| n.next);
        }

        dummy.next
    }
}
