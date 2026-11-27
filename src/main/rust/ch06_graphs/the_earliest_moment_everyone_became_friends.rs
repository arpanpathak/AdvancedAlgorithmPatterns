struct DisjointSet {
    parent: Vec<usize>,
    rank: Vec<i32>,
    components: i32,
}

impl DisjointSet {
    fn new(n: usize) -> Self {
        DisjointSet { parent: (0..n).collect(), rank: vec![0; n], components: n as i32 }
    }

    fn find(&mut self, x: usize) -> usize {
        if self.parent[x] != x {
            let root = self.find(self.parent[x]);
            self.parent[x] = root;                       // path compression
        }
        self.parent[x]
    }

    fn union(&mut self, x: usize, y: usize) {
        let (rx, ry) = (self.find(x), self.find(y));
        if rx == ry { return; }                          // no merge
        if self.rank[rx] > self.rank[ry] { self.parent[ry] = rx; }
        else if self.rank[rx] < self.rank[ry] { self.parent[rx] = ry; }
        else { self.parent[ry] = rx; self.rank[rx] += 1; }   // tie
        self.components -= 1;                            // one fewer component
    }
}

impl Solution {
    /// @param logs [timestamp, x, y] friendship events
    /// @param n    number of people
    /// @return     earliest time everyone is connected, or -1
    pub fn earliest_acq(logs: Vec<Vec<i32>>, n: i32) -> i32 {
        let mut logs = logs;
        logs.sort_by_key(|l| l[0]);                      // time order
        let mut ds = DisjointSet::new(n as usize);

        for log in logs {
            ds.union(log[1] as usize, log[2] as usize);
            if ds.components == 1 { return log[0]; }     // everyone connected
        }
        -1
    }
}
