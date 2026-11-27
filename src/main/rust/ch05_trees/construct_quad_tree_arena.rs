// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct QuadNode {
    val: bool,
    is_leaf: bool,
    top_left: Option<NodeIndex>,
    top_right: Option<NodeIndex>,
    bottom_left: Option<NodeIndex>,
    bottom_right: Option<NodeIndex>,
}

struct QuadArena {
    nodes: Vec<QuadNode>,
}

impl QuadArena {
    pub fn construct(grid: &[Vec<i32>]) -> (Self, Option<NodeIndex>) {
        if grid.is_empty() {
            return (Self { nodes: Vec::new() }, None);
        }

        let mut arena = Self { nodes: Vec::new() };
        let root = arena.build(grid, 0, 0, grid.len());
        (arena, Some(root))
    }

    fn is_uniform(grid: &[Vec<i32>], row: usize, col: usize, size: usize) -> bool {
        let first = grid[row][col];
        (row..row + size).all(|r| (col..col + size).all(|c| grid[r][c] == first))
    }

    fn build(&mut self, grid: &[Vec<i32>], row: usize, col: usize, size: usize) -> NodeIndex {
        if Self::is_uniform(grid, row, col, size) {
            return self.push(QuadNode {
                val: grid[row][col] == 1,
                is_leaf: true,
                top_left: None,
                top_right: None,
                bottom_left: None,
                bottom_right: None,
            });
        }

        let h = size / 2;
        let top_left = Some(self.build(grid, row, col, h));
        let top_right = Some(self.build(grid, row, col + h, h));
        let bottom_left = Some(self.build(grid, row + h, col, h));
        let bottom_right = Some(self.build(grid, row + h, col + h, h));

        self.push(QuadNode {
            val: true,
            is_leaf: false,
            top_left,
            top_right,
            bottom_left,
            bottom_right,
        })
    }

    fn push(&mut self, node: QuadNode) -> NodeIndex {
        let id = self.nodes.len();
        self.nodes.push(node);
        id
    }
}
