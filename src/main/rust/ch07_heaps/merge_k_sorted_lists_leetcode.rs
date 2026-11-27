// LeetCode Rust Signature
impl Solution {
    /// @param lists k sorted linked lists
    /// @return      merged sorted list (divide & conquer, bottom-up)
    pub fn merge_k_lists(mut lists: Vec<Option<Box<ListNode>>>) -> Option<Box<ListNode>> {
        if lists.is_empty() {
            return None;
        }

        fn merge_two(
            mut a: Option<Box<ListNode>>,
            mut b: Option<Box<ListNode>>,
        ) -> Option<Box<ListNode>> {
            let mut dummy = Box::new(ListNode::new(0));
            let mut cur = &mut dummy;

            while let (Some(na), Some(nb)) = (a.as_ref(), b.as_ref()) {
                let mut chosen = if na.val < nb.val {
                    let mut node = a.take()?;
                    a = node.next.take();
                    node
                } else {
                    let mut node = b.take()?;
                    b = node.next.take();
                    node
                };
                chosen.next = None;
                cur.next = Some(chosen);
                if let Some(ref mut next_cur) = cur.next {
                    cur = next_cur;
                }
            }
            cur.next = a.or(b);
            dummy.next
        }

        let mut interval = 1;
        let n = lists.len();

        while interval < n {
            let mut i = 0;

            while i + interval < n {
                let right = lists[i + interval].take();
                let left = lists[i].take();
                lists[i] = merge_two(left, right);
                i += interval * 2;
            }
            interval *= 2;
        }
        lists[0].take()
    }
}
