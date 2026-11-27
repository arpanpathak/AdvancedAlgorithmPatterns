# Chapter 5: Trees

<img class="plate" src="../art/ch05-plate.svg" alt="Chapter 05 cover plate">

> **Source:** `src/main/kotlin/tree/` (71 files : the biggest folder after arrays and graphs)
>
> **Core principle:** Trees are *recursive data structures*: the root is a node whose children are themselves trees. Nearly every tree algorithm evaluates the left subtree, evaluates the right subtree, and combines the results at the root under a deliberately chosen traversal order.
>
> **Prerequisites:** Recursion and the two-pointer fundamentals covered in [Chapter 3](../ch03-arrays/index.md) for iterative variants.

## Problems at a glance (core set)

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 5.1 | Maximum Depth Of Binary Tree | post-order recursion | $O(n)$ | [→](maximum-depth-of-binary-tree.md) |
| 5.2 | Binary Tree Level Order Traversal | BFS with level fencing | $O(n)$ | [→](binary-tree-level-order-traversal.md) |
| 5.3 | Lowest Common Ancestor | post-order target propagation | $O(n)$ | [→](lowest-common-ancestor.md) |
| 5.4 | Binary Tree Maximum Path Sum | post-order with global optimum | $O(n)$ | [→](binary-tree-maximum-path-sum.md) |
| 5.5 | Serialize And Deserialize Binary Tree | pre-order with null sentinels | $O(n)$ | [→](serialize-and-deserialize-binary-tree.md) |
| 5.6 | Binary Tree Inorder Traversal (Iterative) | explicit stack | $O(n)$ | [→](binary-tree-inorder-traversal-iterative.md) |
| 5.7 | Construct Tree From Preorder And Inorder | index map and range recursion | $O(n)$ | [→](construct-binary-tree-from-preorder-and-inorder.md) |
| 5.8 | Binary Tree Right Side View | DFS first-per-level | $O(n)$ | [→](binary-tree-right-side-view.md) |
| 5.9 | Path Sum III | prefix sums on a tree | $O(n)$ | [→](path-sum-iii.md) |
| 5.10 | Diameter Of Binary Tree | post-order height and global optimum | $O(n)$ | [→](diameter-of-binary-tree.md) |
| 5.11 | Recover Binary Search Tree | in-order inversion detection | $O(n)$ | [→](recover-binary-search-tree.md) |
| 5.12 | All Nodes Distance K | parent map and three-direction DFS | $O(n)$ | [→](all-nodes-distance-k.md) |
| 5.13 | Binary Tree ZigZag | level fence with deque insertion | $O(n)$ | [→](zigzag-level-order.md) |
| 5.14 | Count Good Nodes | running-maximum DFS | $O(n)$ | [→](count-good-nodes.md) |
| 5.15 | Populating Next Right Pointers | $O(1)$-space level threading | $O(n)$ | [→](populating-next-right-pointers.md) |
| 5.16 | Delete Node In A BST | successor splice | $O(h)$ | [→](delete-node-in-a-bst.md) |
| 5.17 | Find Largest Value Per Row | BFS level maximum | $O(n)$ | [→](find-largest-value-in-each-tree-row.md) |
| 5.18 | Sum Root To Leaf Numbers | carry-down DFS | $O(n)$ | [→](sum-root-to-leaf-numbers.md) |
| 5.19 | Recover A Tree From Preorder | depth-guided reconstruction | $O(n)$ | [→](recover-a-tree-from-preorder.md) |
| 5.20 | Range Sum Of BST | pruned traversal | $O(h+k)$ | [→](range-sum-of-bst.md) |
| 5.21 | Longest Univalue Path | post-order chains | $O(n)$ | [→](longest-univalue-path.md) |
| 5.22 | Leaf-Similar Trees | leaf-sequence comparison | $O(n)$ | [→](leaf-similar-trees.md) |
| 5.24 | Inorder Successor In BST | successor-tracking walk | $O(h)$ | [→](inorder-successor.md) |
| 5.25 | House Robber III | two-state tree DP | $O(n)$ | [→](house-robber-iii.md) |
| 5.26 | Level Order Traversal II | BFS level fence with reversal | $O(n)$ | [→](binary-tree-level-order-traversal-ii.md) |
| 5.27 | Unique Binary Search Trees | Catalan DP | $O(n^2)$ | [→](unique-binary-search-trees.md) |
| 5.28 | Unique Binary Search Trees II | Cartesian tree generation | $O(C_n)$ | [→](unique-binary-search-trees-ii.md) |
| 5.29 | Lowest Common Ancestor III | parent-pointer ascent | $O(d_p+d_q)$ | [→](lowest-common-ancestor-iii.md) |
| 5.30 | Step-By-Step Directions | LCA and path strings | $O(n)$ | [→](step-by-step-directions.md) |
| 5.31 | Balanced Binary Tree | height check with early exit | $O(n)$ | [→](balanced-binary-tree.md) |
| 5.32 | Count Nodes Equal To Average | subtree sum-count pair | $O(n)$ | [→](count-nodes-equal-to-average.md) |
| 5.33 | Minimum Time To Collect All Apples | post-order cost DFS | $O(n)$ | [→](minimum-time-to-collect-all-apples.md) |
| 5.34 | BST To Greater Sum Tree | reverse in-order traversal | $O(n)$ | [→](binary-search-tree-to-greater-sum-tree.md) |
| 5.35 | Path Sum | target subtraction | $O(n)$ | [→](path-sum.md) |
| 5.36 | Serialize And Deserialize N-ary Tree | pre-order with child-count encoding | $O(n)$ | [→](serialize-and-deserialize-n-ary-tree.md) |
| 5.37 | Construct Quad Tree | divide-and-conquer spatial partition | $O(n^2)$ | [→](construct-quad-tree.md) |
| 5.38 | Boundary of Binary Tree | three-phase boundary decomposition (left spine, leaves, reversed right spine) | $O(h)$ | [→](boundary-of-binary-tree.md) |
| 5.39 | Construct Binary Tree from Inorder and Postorder | reverse postorder cursor with inorder index-map partitioning | $O(n)$ | [→](construct-binary-tree-from-inorder-and-postorder.md) |
| 5.40 | Maximum Sum BST in Binary Tree | bottom-up postorder DP returning `(isBST, sum, min, max)` | $O(1)$ | [→](maximum-sum-bst-in-binary-tree.md) |
| 5.41 | Maximum Width of Binary Tree | level-order BFS with complete-binary-tree heap indexing | $O(1)$ | [→](maximum-width-of-binary-tree.md) |
| 5.42 | Vertical Order Traversal of a Binary Tree | coordinate-indexed BFS with column bucketing and min/max column bounds | $O(n)$ | [→](vertical-order-traversal-of-a-binary-tree.md) |
| 5.43 | Average of Levels in Binary Tree | level-batched BFS with 64-bit floating-point sum accumulation | $O(1)$ | [→](average-of-levels-in-binary-tree.md) |
| 5.44 | Closest Binary Search Tree Value | iterative BST binary search with tie-breaking distance update | $O(n)$ | [→](closest-binary-search-tree-value.md) |
| 5.45 | QuadTree Spatial Place Finding | 2D hierarchical space partitioning (QuadTree) with bounding-box pruning and expanding-window $k$-NN | $O(d)$ | [→](quadtree-spatial-place-finding.md) |

## Additional implementations in the tree directory

The [`src/main/kotlin/tree/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/tree/) directory is organized by specialization: `bst/` (Recover BST, BST Iterator, Inorder Successor, Delete Node, Unique BSTs, My Calendar), `bfs/` (Level Order II, Right Side View, Largest Value Per Row, Completeness, Averages), `segment/` (Segment Tree, Dynamic Segment Tree, Iterative Segment Tree), `fenwick/` (Fenwick Tree, Range Sum Query 2D Mutable), `mst/` (Prim and Kruskal on points), `interval/`, and standalone tree problems (Diameter, Path Sum II and III, Zigzag, Vertical Order, Boundary, Symmetric, Construct from Preorder and Inorder or Inorder and Postorder, Populate Next Right, All Nodes Distance K, Serialize N-ary, Maximum Product of Split, Count Good Nodes).

Additional pages are appended to the table above as they are completed.
