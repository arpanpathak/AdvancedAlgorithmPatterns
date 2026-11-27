struct MinStack {
    stack: Vec<i32>,
    min_stack: Vec<i32>, // history of running minimums
}

impl MinStack {
    fn new() -> Self {
        Self {
            stack: Vec::new(),
            min_stack: Vec::new(),
        }
    }

    /// @param val value to push
    fn push(&mut self, val: i32) {
        self.stack.push(val);
        if self.min_stack.last().map_or(true, |&m| val <= m) {
            self.min_stack.push(val);
        }
    }

    fn pop(&mut self) {
        if let (Some(v), Some(&m)) = (self.stack.pop(), self.min_stack.last()) {
            if v == m {
                self.min_stack.pop();
            }
        }
    }

    fn top(&self) -> i32 {
        self.stack.last().map_or(0, |&v| v)
    }

    fn get_min(&self) -> i32 {
        self.min_stack.last().map_or(0, |&v| v)
    }
}
