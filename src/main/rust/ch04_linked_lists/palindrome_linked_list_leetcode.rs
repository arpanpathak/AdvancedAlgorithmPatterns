// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     true iff the list reads the same forward and backward
    pub fn is_palindrome(mut head: Option<Box<ListNode>>) -> bool {
        let mut len = 0;
        let mut curr = head.as_ref();

        while let Some(node) = curr {
            len += 1;
            curr = node.next.as_ref();
        }
        if len <= 1 {
            return true;
        }

        // Split after the first ceil(len / 2) nodes in place
        let mut split = &mut head;

        for _ in 0..((len + 1) / 2) {
            split = &mut split.as_mut().unwrap().next;
        }
        let mut second = split.take();

        // Reverse the second half in place
        let mut prev = None;

        while let Some(mut node) = second {
            let next = node.next.take();
            node.next = prev;
            prev = Some(node);
            second = next;
        }

        // Compare the first half against the reversed second half
        let mut first = head.as_ref();
        let mut rev = prev.as_ref();

        while let (Some(a), Some(b)) = (first, rev) {
            if a.val != b.val {
                return false;
            }
            first = a.next.as_ref();
            rev = b.next.as_ref();
        }

        true
    }
}
