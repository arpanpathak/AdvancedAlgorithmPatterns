struct MyCircularQueue {
    queue: Vec<i32>,
    front: usize,
    rear: usize,
    size: usize,
}

impl MyCircularQueue {
    fn new(k: i32) -> Self {
        Self { queue: vec![0; k as usize], front: 0, rear: 0, size: 0 }
    }

    /// @param value value to enqueue
    /// @return      false if full
    fn en_queue(&mut self, value: i32) -> bool {
        if self.is_full() { return false; }
        self.queue[self.rear] = value;
        self.rear = (self.rear + 1) % self.queue.len();
        self.size += 1;
        true
    }

    /// @return false if empty
    fn de_queue(&mut self) -> bool {
        if self.is_empty() { return false; }
        self.front = (self.front + 1) % self.queue.len();
        self.size -= 1;
        true
    }

    fn front(&self) -> i32 { self.queue[self.front] }

    fn rear(&self) -> i32 { self.queue[(self.rear + self.queue.len() - 1) % self.queue.len()] }

    fn is_empty(&self) -> bool { self.size == 0 }

    fn is_full(&self) -> bool { self.size == self.queue.len() }
}
