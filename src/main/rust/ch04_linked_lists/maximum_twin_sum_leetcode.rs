// LeetCode Rust Signature
impl Solution {
    /// @param head list head
    /// @return     max twin sum
    pub fn pair_sum(mut head: Option<Box<ListNode>>) -> i32 {
        let mut len = 0;
        let mut curr = head.as_ref();

        while let Some(node) = curr {
            len += 1;
            curr = node.next.as_ref();
        }

        // Split the list at the midpoint in place without cloning nodes
        let mut split = &mut head;

        for _ in 0..(len / 2) {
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

        let mut best = 0;
        let mut first = head.as_ref();
        let mut rev = prev.as_ref();

        while let (Some(a), Some(b)) = (first, rev) {
            best = best.max(a.val + b.val);
            first = a.next.as_ref();
            rev = b.next.as_ref();
        }

        best
    }
}
