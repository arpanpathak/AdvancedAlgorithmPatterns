use std::collections::{HashSet, VecDeque};

impl Solution {
    /// @param start_gene starting gene string
    /// @param end_gene   target gene string
    /// @param bank       valid gene strings
    /// @return           min mutations, or -1
    pub fn min_mutation(start_gene: String, end_gene: String, bank: Vec<String>) -> i32 {
        let bases = ['A', 'C', 'G', 'T'];
        let mut gene_bank: HashSet<String> = bank.into_iter().collect();
        if !gene_bank.contains(&end_gene) { return -1; }

        let mut queue = VecDeque::new();
        queue.push_back(start_gene);
        let mut mutations = 0;

        while let Some(gene) = queue.pop_front() {
            mutations += 1;
            let size = queue.len();          // (level-fenced in the Kotlin version; same idea)

            let mut arr: Vec<char> = gene.chars().collect();

            for i in 0..8 {
                for &base in &bases {
                    if base != arr[i] {
                        let saved = arr[i];
                        arr[i] = base;
                        let nxt: String = arr.iter().collect();
                        arr[i] = saved;      // restore

                        if gene_bank.remove(&nxt) {   // visited on removal
                            if nxt == end_gene { return mutations; }
                            queue.push_back(nxt);
                        }
                    }
                }
            }
        }
        -1
    }
}
