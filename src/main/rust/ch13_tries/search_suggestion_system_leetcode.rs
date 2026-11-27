// LeetCode Rust Signature
impl Solution {
    pub fn suggested_products(products: Vec<String>, search_word: String) -> Vec<Vec<String>> {
        let mut nodes = vec![([None::<usize>; 26], false)];

        for product in &products {
            let mut curr = 0;

            for b in product.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], false));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
            }
            nodes[curr].1 = true;
        }

        fn collect(
            node: usize,
            buf: &mut String,
            nodes: &[([Option<usize>; 26], bool)],
            out: &mut Vec<String>,
        ) {
            if out.len() == 3 {
                return;
            }
            if nodes[node].1 {
                out.push(buf.clone());
            }

            for (slot, &child) in nodes[node].0.iter().enumerate() {
                let Some(next) = child else { continue };
                buf.push((b'a' + slot as u8) as char);
                collect(next, buf, nodes, out);
                buf.pop();
                if out.len() == 3 {
                    return;
                }
            }
        }

        let mut result = Vec::with_capacity(search_word.len());
        let mut curr: Option<usize> = Some(0);
        let mut prefix = String::new();

        for b in search_word.bytes() {
            prefix.push(b as char);
            curr = curr.and_then(|n| nodes[n].0[(b - b'a') as usize]);
            let mut matches = Vec::new();
            if let Some(node) = curr {
                collect(node, &mut prefix, &nodes, &mut matches);
            }
            result.push(matches);
        }

        result
    }
}
