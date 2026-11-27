use std::collections::HashMap;

pub enum SocialOp<'a> {
    Friend(&'a str, &'a str),
    Unfriend(&'a str, &'a str),
    Connected(&'a str, &'a str),
}

struct RollbackDsu {
    parent: Vec<usize>,
    size: Vec<usize>,
    history: Vec<(usize, usize)>,
}

impl RollbackDsu {
    fn new(n: usize) -> Self {
        Self {
            parent: (0..n).collect(),
            size: vec![1; n],
            history: Vec::new(),
        }
    }

    fn find(&self, mut x: usize) -> usize {
        while self.parent[x] != x {
            x = self.parent[x];
        }

        x
    }

    fn union(&mut self, u: usize, v: usize) {
        let mut ru = self.find(u);
        let mut rv = self.find(v);
        if ru == rv {
            return;
        }
        if self.size[ru] < self.size[rv] {
            std::mem::swap(&mut ru, &mut rv);
        }
        self.parent[rv] = ru;
        self.size[ru] += self.size[rv];
        self.history.push((rv, ru));
    }

    fn checkpoint(&self) -> usize {
        self.history.len()
    }

    fn rollback(&mut self, checkpoint: usize) {
        while self.history.len() > checkpoint {
            let Some((child, root)) = self.history.pop() else {
                break;
            };
            self.parent[child] = child;
            self.size[root] -= self.size[child];
        }
    }
}

fn add_interval(
    tree: &mut [Vec<(usize, usize)>],
    node: usize,
    l: usize,
    r: usize,
    ql: usize,
    qr: usize,
    edge: (usize, usize),
) {
    if ql > r || qr < l {
        return;
    }
    if ql <= l && r <= qr {
        tree[node].push(edge);
        return;
    }
    let mid = l + (r - l) / 2;
    add_interval(tree, node * 2, l, mid, ql, qr, edge);
    add_interval(tree, node * 2 + 1, mid + 1, r, ql, qr, edge);
}

fn dfs(
    tree: &[Vec<(usize, usize)>],
    queries: &[Option<(usize, usize)>],
    dsu: &mut RollbackDsu,
    answers: &mut Vec<bool>,
    node: usize,
    l: usize,
    r: usize,
) {
    let checkpoint = dsu.checkpoint();

    for &(u, v) in &tree[node] {
        dsu.union(u, v);
    }

    if l == r {
        if let Some((u, v)) = queries[l] {
            answers.push(dsu.find(u) == dsu.find(v));
        }
    } else {
        let mid = l + (r - l) / 2;
        dfs(tree, queries, dsu, answers, node * 2, l, mid);
        dfs(tree, queries, dsu, answers, node * 2 + 1, mid + 1, r);
    }

    dsu.rollback(checkpoint);
}

pub fn process_social_network(ops: &[SocialOp<'_>]) -> Vec<bool> {
    let q = ops.len();
    if q == 0 {
        return Vec::new();
    }

    let mut id_lookup: HashMap<String, usize> = HashMap::new();
    let mut active_since: HashMap<(usize, usize), usize> = HashMap::new();
    let mut tree: Vec<Vec<(usize, usize)>> = vec![Vec::new(); 4 * q];
    let mut queries: Vec<Option<(usize, usize)>> = vec![None; q];

    for (t, op) in ops.iter().enumerate() {
        let (a, b) = match *op {
            SocialOp::Friend(a, b) | SocialOp::Unfriend(a, b) | SocialOp::Connected(a, b) => (a, b),
        };

        let next_u = id_lookup.len();
        let u = *id_lookup.entry(a.to_string()).or_insert(next_u);
        let next_v = id_lookup.len();
        let v = *id_lookup.entry(b.to_string()).or_insert(next_v);
        let edge = if u < v { (u, v) } else { (v, u) };

        match *op {
            SocialOp::Friend(_, _) => {
                active_since.entry(edge).or_insert(t);
            }
            SocialOp::Unfriend(_, _) => {
                if let Some(start) = active_since.remove(&edge) && start < t {
                    add_interval(&mut tree, 1, 0, q - 1, start, t - 1, edge);
                }
            }
            SocialOp::Connected(_, _) => {
                queries[t] = Some((u, v));
            }
        }
    }

    for (edge, start) in active_since {
        add_interval(&mut tree, 1, 0, q - 1, start, q - 1, edge);
    }

    let mut dsu = RollbackDsu::new(id_lookup.len());
    let mut answers = Vec::new();
    dfs(&tree, &queries, &mut dsu, &mut answers, 1, 0, q - 1);
    answers
}
