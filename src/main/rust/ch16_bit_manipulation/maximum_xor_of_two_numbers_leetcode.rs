// LeetCode Rust Signature
impl Solution {
    /// @param nums input array
    /// @return     maximum XOR of any two elements
    pub fn find_maximum_xor(nums: Vec<i32>) -> i32 {
        let mut nodes: Vec<[Option<usize>; 2]> = vec![[None; 2]];

        for &num in &nums {                  // build: MSB first
            let mut curr = 0;

            for i in (0..32).rev() {
                let bit = ((num >> i) & 1) as usize;
                if let Some(next) = nodes[curr][bit] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push([None; 2]);
                    nodes[curr][bit] = Some(next);
                    curr = next;
                }
            }
        }

        let mut best = 0;

        for &num in &nums {                  // query: prefer the opposite bit
            let mut curr = 0;
            let mut cur_xor = 0;

            for i in (0..32).rev() {
                let bit = ((num >> i) & 1) as usize;
                if let Some(opp) = nodes[curr][bit ^ 1] {
                    cur_xor |= 1 << i;
                    curr = opp;
                } else if let Some(same) = nodes[curr][bit] {
                    curr = same;
                }
            }
            best = best.max(cur_xor);
        }

        best
    }
}
