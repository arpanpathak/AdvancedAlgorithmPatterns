// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct TrieNode {
    children: [Option<NodeIndex>; 2],        // bit 0, bit 1
}

pub fn find_maximum_xor(nums: &[i32]) -> i32 {
    let mut nodes = vec![TrieNode::default()];

    for &num in nums {                       // build: MSB first
        let mut curr: NodeIndex = 0;

        for i in (0..32).rev() {
            let bit = ((num >> i) & 1) as usize;
            curr = match nodes[curr].children[bit] {
                Some(next) => next,
                None => {
                    let next = nodes.len();
                    nodes.push(TrieNode::default());
                    nodes[curr].children[bit] = Some(next);
                    next
                }
            };
        }
    }

    let mut best = 0;

    for &num in nums {                       // query: prefer the opposite bit
        let mut curr: NodeIndex = 0;
        let mut cur_xor = 0;

        for i in (0..32).rev() {
            let bit = ((num >> i) & 1) as usize;
            if let Some(opp) = nodes[curr].children[bit ^ 1] {
                cur_xor |= 1 << i;
                curr = opp;
            } else if let Some(same) = nodes[curr].children[bit] {
                curr = same;
            }
        }
        best = best.max(cur_xor);
    }

    best
}
