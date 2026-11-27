struct CustomStack {
    stack: Vec<i32>,
    inc: Vec<i32>,
    max_size: usize,
}

impl CustomStack {
    /// @param max_size capacity
    fn new(max_size: i32) -> Self {
        CustomStack { stack: Vec::new(), inc: vec![0; max_size as usize], max_size: max_size as usize }
    }

    /// @param x element to push (ignored when full)
    fn push(&mut self, x: i32) {
        if self.stack.len() < self.max_size {
            self.stack.push(x);
        }
    }

    /// @return the popped value (with any pending increments), or -1 when empty
    fn pop(&mut self) -> i32 {
        let Some(x) = self.stack.pop() else { return -1; };
        let i = self.stack.len();                    // index AFTER pop = position of x
        let value = x + self.inc[i];
        if i > 0 {
            self.inc[i - 1] += self.inc[i];          // carry the increment to the element below
        }
        self.inc[i] = 0;                             // reset after applying
        value
    }

    /// @param k apply to the bottom k elements  @param val amount to add
    fn increment(&mut self, k: i32, val: i32) {
        let limit = (k as usize).min(self.stack.len()).saturating_sub(1);
        self.inc[limit] += val;                      // one write covers the bottom k
    }
}
