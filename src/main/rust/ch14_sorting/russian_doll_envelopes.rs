impl Solution {
    /// @param envelopes [width, height] pairs
    /// @return         max number of nestable envelopes
    pub fn max_envelopes(mut envelopes: Vec<Vec<i32>>) -> i32 {
        envelopes.sort_by(|a, b| a[0].cmp(&b[0]).then(b[1].cmp(&a[1])));  // width asc, height desc

        let mut tails: Vec<i32> = Vec::new();

        for e in &envelopes {
            match tails.binary_search(&e[1]) {     // patience sorting
                Ok(i) => tails[i] = e[1],
                Err(i) => {
                    if i == tails.len() { tails.push(e[1]); }   // extends the longest sequence
                    else { tails[i] = e[1]; }                  // replaces a tail
                }
            }
        }
        tails.len() as i32
    }
}
