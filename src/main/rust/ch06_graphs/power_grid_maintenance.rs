use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    pub fn process_queries(
        c: i32,
        connections: Vec<Vec<i32>>,
        queries: Vec<Vec<i32>>,
    ) -> Vec<i32> {
        let n = c as usize;
        let mut parent: Vec<usize> = (0..=n).collect();
        let mut rank = vec![0u8; n + 1];

        fn find(parent: &mut [usize], mut x: usize) -> usize {
            while parent[x] != x {
                parent[x] = parent[parent[x]];
                x = parent[x];
            }

            x
        }

        for edge in connections {
            let (u, v) = (edge[0] as usize, edge[1] as usize);
            let ra = find(&mut parent, u);
            let rb = find(&mut parent, v);
            if ra == rb {
                continue;
            }
            if rank[ra] < rank[rb] {
                parent[ra] = rb;
            } else if rank[ra] > rank[rb] {
                parent[rb] = ra;
            } else {
                parent[rb] = ra;
                rank[ra] += 1;
            }
        }

        let mut heaps: HashMap<usize, BinaryHeap<Reverse<usize>>> = HashMap::new();

        for station in 1..=n {
            let root = find(&mut parent, station);
            heaps.entry(root).or_default().push(Reverse(station));
        }

        let mut online = vec![true; n + 1];
        let mut answers = Vec::new();

        for query in queries {
            let q_type = query[0];
            let x = query[1] as usize;

            if q_type == 2 {
                online[x] = false;
                continue;
            }

            if online[x] {
                answers.push(x as i32);
                continue;
            }

            let root = find(&mut parent, x);
            let Some(heap) = heaps.get_mut(&root) else {
                answers.push(-1);
                continue;
            };

            while let Some(&Reverse(top)) = heap.peek() {
                if online[top] {
                    break;
                }
                heap.pop();
            }

            let chosen = heap.peek().map_or(-1, |&Reverse(top)| top as i32);
            answers.push(chosen);
        }

        answers
    }
}
