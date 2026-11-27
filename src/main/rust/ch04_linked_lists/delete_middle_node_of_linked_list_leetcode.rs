// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     list without the middle node
    pub fn delete_middle(mut head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
        if head.as_ref().and_then(|n| n.next.as_ref()).is_none() {
            return None;
        }

        let mut len = 0;
        let mut cur = head.as_deref();

        while let Some(node) = cur {
            len += 1;
            cur = node.next.as_deref();
        }

        let mut prev = head.as_deref_mut()?;

        for _ in 0..(len / 2 - 1) {
            prev = prev.next.as_deref_mut()?;
        }
        let next = prev.next.as_mut().and_then(|mid| mid.next.take());
        prev.next = next;
        head
    }
}
