struct ProductOfNumbers {
    prefix: Vec<i32>,
}

impl ProductOfNumbers {
    fn new() -> Self { Self { prefix: vec![1] } }

    /// @param num number to append
    fn add(&mut self, num: i32) {
        if num == 0 {
            self.prefix = vec![1];
        } else {
            let last = *self.prefix.last().unwrap();
            self.prefix.push(last * num);
        }
    }

    /// @param k window size
    /// @return  product of the last k numbers
    fn get_product(&self, k: i32) -> i32 {
        let k = k as usize;
        if k >= self.prefix.len() { return 0; }
        let last = *self.prefix.last().unwrap();
        last / self.prefix[self.prefix.len() - k - 1]
    }
}
