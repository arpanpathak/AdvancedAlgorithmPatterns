impl Solution {
    /// @param adj     job -> compatible workers
    /// @param workers number of workers
    /// @return        maximum number of jobs that can be matched
    pub fn max_matching(adj: Vec<Vec<usize>>, workers: usize) -> i32 {
        fn can_match(job: usize, adj: &[Vec<usize>], visited: &mut [bool], matched: &mut [i32]) -> bool {
            for &worker in &adj[job] {
                if !visited[worker] {
                    visited[worker] = true;
                    // free worker, or the incumbent job can be reassigned
                    if matched[worker] == -1 || can_match(matched[worker] as usize, adj, visited, matched) {
                        matched[worker] = job as i32;
                        return true;
                    }
                }
            }

            false
        }

        let mut matched = vec![-1i32; workers];
        let mut result = 0;

        for job in 0..adj.len() {
            let mut visited = vec![false; workers];
            if can_match(job, &adj, &mut visited, &mut matched) {
                result += 1;
            }
        }

        result
    }
}
