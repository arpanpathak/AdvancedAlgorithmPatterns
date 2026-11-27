use std::collections::HashMap;

struct UnionFind {
    parent: HashMap<String, String>,
    rank: HashMap<String, usize>,
}

impl UnionFind {
    fn new() -> Self { Self { parent: HashMap::new(), rank: HashMap::new() } }

    fn add(&mut self, x: String) {
        self.parent.entry(x.clone()).or_insert_with(|| x.clone());
        self.rank.entry(x).or_insert(0);
    }

    fn find(&mut self, x: String) -> String {
        let p = self.parent.get(&x).unwrap().clone();
        if p != x {
            let root = self.find(p);
            self.parent.insert(x, root.clone());
            root
        } else {
            x
        }
    }

    fn union(&mut self, x: String, y: String) {
        let rx = self.find(x);
        let ry = self.find(y);
        if rx == ry { return; }
        let (rrx, rry) = (self.rank[&rx], self.rank[&ry]);
        if rrx < rry { self.parent.insert(rx, ry); }
        else if rrx > rry { self.parent.insert(ry, rx); }
        else { self.parent.insert(ry, rx.clone()); self.rank.insert(rx, rrx + 1); }
    }
}

impl Solution {
    /// @param accounts [name, email...] lists
    /// @return        merged accounts with sorted unique emails
    pub fn accounts_merge(accounts: Vec<Vec<String>>) -> Vec<Vec<String>> {
        let mut uf = UnionFind::new();
        let mut email_to_name: HashMap<String, String> = HashMap::new();

        for account in &accounts {
            let name = account[0].clone();

            for email in account.iter().skip(1) {
                email_to_name.insert(email.clone(), name.clone());
                uf.add(email.clone());
                uf.union(account[1].clone(), email.clone());
            }
        }

        let mut groups: HashMap<String, Vec<String>> = HashMap::new();

        for email in email_to_name.keys() {
            groups.entry(uf.find(email.clone())).or_default().push(email.clone());
        }

        let mut result = Vec::new();

        for mut emails in groups.into_values() {
            emails.sort();
            let name = email_to_name[&emails[0]].clone();
            let mut merged = vec![name];
            merged.append(&mut emails);
            result.push(merged);
        }

        result
    }
}
