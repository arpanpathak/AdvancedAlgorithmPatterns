use std::collections::VecDeque;

impl Solution {
    /// @param num_courses    total number of courses
    /// @param prerequisites  pairs [course, pre_req]: pre_req must come before course
    /// @return               any valid course order, or an empty array if a cycle exists
    pub fn find_order(num_courses: i32, prerequisites: Vec<Vec<i32>>) -> Vec<i32> {
        let n = num_courses as usize;
        let mut graph = vec![Vec::new(); n];
        let mut in_degree = vec![0i32; n];

        for pre in prerequisites {
            graph[pre[1] as usize].push(pre[0] as usize);
            in_degree[pre[0] as usize] += 1;
        }

        let mut queue: VecDeque<usize> = (0..n).filter(|&i| in_degree[i] == 0).collect();
        let mut result = Vec::new();

        while let Some(course) = queue.pop_front() {
            result.push(course as i32);

            for &next in &graph[course] {
                in_degree[next] -= 1;
                if in_degree[next] == 0 {
                    queue.push_back(next);
                }
            }
        }

        if result.len() == n { result } else { Vec::new() }
    }
}
