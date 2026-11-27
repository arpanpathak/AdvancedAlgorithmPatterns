// Idiomatic Rust (Arena / Simplified)
use std::cmp::Ordering;
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    score: i32,
    id: String,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
    size: usize,
}

pub struct LeaderboardOrderStatisticTree {
    scores: HashMap<String, i32>,
    nodes: Vec<Node>,
    root: Option<NodeIndex>,
}

impl LeaderboardOrderStatisticTree {
    pub fn new() -> Self {
        Self {
            scores: HashMap::new(),
            nodes: Vec::new(),
            root: None,
        }
    }

    pub fn update_score(&mut self, id: String, new_score: i32) {
        if let Some(&old_score) = self.scores.get(&id) {
            self.root = self.delete(self.root, old_score, &id);
        }

        self.scores.insert(id.clone(), new_score);
        self.root = Some(self.insert(self.root, new_score, id));
    }

    pub fn get_streamer_at_rank(&self, k: usize) -> Option<&str> {
        self.find_kth_largest(self.root, k)
    }

    fn subtree_size(&self, node: Option<NodeIndex>) -> usize {
        node.map_or(0, |idx| self.nodes[idx].size)
    }

    fn refresh_size(&mut self, idx: NodeIndex) {
        let left_sz = self.subtree_size(self.nodes[idx].left);
        let right_sz = self.subtree_size(self.nodes[idx].right);
        self.nodes[idx].size = left_sz + right_sz + 1;
    }

    fn cmp_key(score_a: i32, id_a: &str, score_b: i32, id_b: &str) -> Ordering {
        score_a.cmp(&score_b).then_with(|| id_a.cmp(id_b))
    }

    fn insert(&mut self, node: Option<NodeIndex>, score: i32, id: String) -> NodeIndex {
        let Some(idx) = node else {
            let new_idx = self.nodes.len();
            self.nodes.push(Node {
                score,
                id,
                left: None,
                right: None,
                size: 1,
            });
            return new_idx;
        };

        let go_left = Self::cmp_key(score, &id, self.nodes[idx].score, &self.nodes[idx].id)
            == Ordering::Less;

        if go_left {
            let left = self.insert(self.nodes[idx].left, score, id);
            self.nodes[idx].left = Some(left);
        } else {
            let right = self.insert(self.nodes[idx].right, score, id);
            self.nodes[idx].right = Some(right);
        }

        self.refresh_size(idx);
        idx
    }

    fn min_index(&self, mut idx: NodeIndex) -> NodeIndex {
        while let Some(left) = self.nodes[idx].left {
            idx = left;
        }

        idx
    }

    fn delete(&mut self, node: Option<NodeIndex>, score: i32, id: &str) -> Option<NodeIndex> {
        let idx = node?;

        match Self::cmp_key(score, id, self.nodes[idx].score, &self.nodes[idx].id) {
            Ordering::Less => {
                let left = self.delete(self.nodes[idx].left, score, id);
                self.nodes[idx].left = left;
                self.refresh_size(idx);
                Some(idx)
            }
            Ordering::Greater => {
                let right = self.delete(self.nodes[idx].right, score, id);
                self.nodes[idx].right = right;
                self.refresh_size(idx);
                Some(idx)
            }
            Ordering::Equal => {
                let Some(right_idx) = self.nodes[idx].right else {
                    return self.nodes[idx].left;
                };
                if self.nodes[idx].left.is_none() {
                    return Some(right_idx);
                }

                let succ_idx = self.min_index(right_idx);
                let succ_score = self.nodes[succ_idx].score;
                let succ_id = self.nodes[succ_idx].id.clone();

                self.nodes[idx].score = succ_score;
                self.nodes[idx].id = succ_id.clone();
                let new_right = self.delete(Some(right_idx), succ_score, &succ_id);
                self.nodes[idx].right = new_right;
                self.refresh_size(idx);
                Some(idx)
            }
        }
    }

    fn find_kth_largest(&self, node: Option<NodeIndex>, k: usize) -> Option<&str> {
        let idx = node?;
        if k == 0 || k > self.nodes[idx].size {
            return None;
        }

        let right_size = self.subtree_size(self.nodes[idx].right);
        if k == right_size + 1 {
            return Some(&self.nodes[idx].id);
        }
        if k <= right_size {
            return self.find_kth_largest(self.nodes[idx].right, k);
        }

        self.find_kth_largest(self.nodes[idx].left, k - right_size - 1)
    }
}
