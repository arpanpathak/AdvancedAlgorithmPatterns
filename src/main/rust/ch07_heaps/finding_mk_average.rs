use std::collections::{BTreeMap, VecDeque};

#[derive(Default)]
struct MultiSet {
    counts: BTreeMap<i32, usize>,
    len: usize,
    sum: i64,
}

impl MultiSet {
    fn insert(&mut self, v: i32) {
        *self.counts.entry(v).or_insert(0) += 1;
        self.len += 1;
        self.sum += v as i64;
    }

    fn remove(&mut self, v: i32) -> bool {
        let Some(c) = self.counts.get_mut(&v) else { return false; };
        *c -= 1;
        if *c == 0 {
            self.counts.remove(&v);
        }
        self.len -= 1;
        self.sum -= v as i64;
        true
    }

    fn pop_first(&mut self) -> Option<i32> {
        let &v = self.counts.keys().next()?;
        self.remove(v);
        Some(v)
    }

    fn pop_last(&mut self) -> Option<i32> {
        let &v = self.counts.keys().next_back()?;
        self.remove(v);
        Some(v)
    }
}

struct MKAverage {
    m: usize,
    k: usize,
    window: VecDeque<i32>,
    low: MultiSet,
    mid: MultiSet,
    high: MultiSet,
}

impl MKAverage {
    fn new(m: i32, k: i32) -> Self {
        Self {
            m: m as usize,
            k: k as usize,
            window: VecDeque::new(),
            low: MultiSet::default(),
            mid: MultiSet::default(),
            high: MultiSet::default(),
        }
    }

    fn add_element(&mut self, num: i32) {
        self.window.push_back(num);
        if self.low.len < self.k || self.low.counts.keys().next_back().is_some_and(|&max| num <= max) {
            self.low.insert(num);
        } else if self.high.len < self.k || self.high.counts.keys().next().is_some_and(|&min| num >= min) {
            self.high.insert(num);
        } else {
            self.mid.insert(num);
        }

        if self.window.len() > self.m {
            if let Some(oldest) = self.window.pop_front() {
                if !self.low.remove(oldest) && !self.high.remove(oldest) {
                    self.mid.remove(oldest);
                }
            }
        }

        while self.low.len > self.k {
            if let Some(x) = self.low.pop_last() { self.mid.insert(x); }
        }

        while self.high.len > self.k {
            if let Some(x) = self.high.pop_first() { self.mid.insert(x); }
        }

        while self.low.len < self.k && self.mid.len > 0 {
            if let Some(x) = self.mid.pop_first() { self.low.insert(x); }
        }

        while self.high.len < self.k && self.mid.len > 0 {
            if let Some(x) = self.mid.pop_last() { self.high.insert(x); }
        }
    }

    fn calculate_mk_average(&self) -> i32 {
        if self.window.len() < self.m {
            return -1;
        }
        (self.mid.sum / (self.m - 2 * self.k) as i64) as i32
    }
}
