struct FenwickTree {
    tree: Vec<i64>,
}

impl FenwickTree {
    fn new(size: usize) -> Self { Self { tree: vec![0; size + 1] } }

    fn update(&mut self, mut index: usize, delta: i64) {
        while index < self.tree.len() {
            self.tree[index] += delta;
            index += index & index.wrapping_neg();      // next ancestor
        }
    }

    fn query(&self, mut index: usize) -> i64 {
        let mut total = 0;

        while index > 0 {
            total += self.tree[index];
            index -= index & index.wrapping_neg();      // parent
        }

        total
    }
}

// Segment tree: same shape as the Kotlin version (4n array, recursive build/query).
// The query's three cases: no overlap (0), full cover (tree[node]),
// and partial overlap (recurse both children) form the entire design.
