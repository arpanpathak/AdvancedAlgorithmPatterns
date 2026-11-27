// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param grid n x n grid (n a power of 2)
    /// @return     quad-tree root
    pub fn construct(grid: Vec<Vec<i32>>) -> Option<Rc<RefCell<Node>>> {
        fn is_uniform(grid: &[Vec<i32>], row: usize, col: usize, size: usize) -> bool {
            let first = grid[row][col];
            (row..row + size).all(|r| (col..col + size).all(|c| grid[r][c] == first))
        }

        fn build(
            grid: &[Vec<i32>],
            row: usize,
            col: usize,
            size: usize,
        ) -> Option<Rc<RefCell<Node>>> {
            if is_uniform(grid, row, col, size) {
                return Some(Rc::new(RefCell::new(Node::new(
                    grid[row][col] == 1,
                    true,
                ))));
            }

            let h = size / 2;
            let node = Rc::new(RefCell::new(Node::new(true, false)));
            {
                let mut n = node.borrow_mut();
                n.top_left = build(grid, row, col, h);
                n.top_right = build(grid, row, col + h, h);
                n.bottom_left = build(grid, row + h, col, h);
                n.bottom_right = build(grid, row + h, col + h, h);
            }
            Some(node)
        }

        build(&grid, 0, 0, grid.len())
    }
}
