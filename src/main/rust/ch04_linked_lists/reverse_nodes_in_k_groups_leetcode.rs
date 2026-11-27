// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @param k    group size
    /// @return     head with each k-group reversed
    pub fn reverse_k_group(mut head: Option<Box<ListNode>>, k: i32) -> Option<Box<ListNode>> {
        let mut cur = &mut head;

        for _ in 0..k {
            if let Some(node) = cur {
                cur = &mut node.next;
            } else {
                return head;
            }
        }

        let mut prev = Self::reverse_k_group(cur.take(), k);

        for _ in 0..k {
            if let Some(mut node) = head {
                head = node.next.take();
                node.next = prev;
                prev = Some(node);
            }
        }

        prev
    }
}
