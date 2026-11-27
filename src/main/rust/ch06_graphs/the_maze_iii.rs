use std::cmp::Ordering;
use std::collections::BinaryHeap;

#[derive(PartialEq, Eq)]
struct State {
    dist: i32,
    x: usize,
    y: usize,
    path: String,
}

impl Ord for State {
    fn cmp(&self, other: &Self) -> Ordering {
        other.dist.cmp(&self.dist)
            .then_with(|| other.path.cmp(&self.path))
    }
}
impl PartialOrd for State { fn partial_cmp(&self, o: &Self) -> Option<Ordering> { Some(self.cmp(o)) } }

impl Solution {
    /// @param maze 0/1 maze
    /// @param ball start cell
    /// @param hole target cell
    /// @return     shortest path directions, or "impossible"
    pub fn find_shortest_way(maze: Vec<Vec<i32>>, ball: Vec<i32>, hole: Vec<i32>) -> String {
        let (m, n) = (maze.len(), maze[0].len());
        let dirs = [(1, 0, 'd'), (0, -1, 'l'), (0, 1, 'r'), (-1, 0, 'u')];
        let (br, bc) = (ball[0] as usize, ball[1] as usize);
        let (hr, hc) = (hole[0] as usize, hole[1] as usize);

        let mut pq: BinaryHeap<State> = BinaryHeap::new();
        let mut best = vec![vec![i32::MAX; n]; m];

        pq.push(State { dist: 0, x: br, y: bc, path: String::new() });

        while let Some(state) = pq.pop() {
            if state.x == hr && state.y == hc { return state.path; }
            if state.dist > best[state.x][state.y] { continue; }
            best[state.x][state.y] = state.dist;

            for (dr, dc, d) in dirs {
                let (mut nx, mut ny, mut nd) = (state.x as i32, state.y as i32, state.dist);

                loop {
                    let (nnx, nny) = (nx + dr, ny + dc);
                    if nnx < 0 || nny < 0 || nnx >= m as i32 || nny >= n as i32
                        || maze[nnx as usize][nny as usize] == 1 { break; }

                    nx = nnx;
                    ny = nny;
                    nd += 1;

                    if nx == hr as i32 && ny == hc as i32 { break; }
                }

                let mut path = state.path.clone();
                path.push(d);
                pq.push(State { dist: nd, x: nx as usize, y: ny as usize, path });
            }
        }
        "impossible".to_string()
    }
}
