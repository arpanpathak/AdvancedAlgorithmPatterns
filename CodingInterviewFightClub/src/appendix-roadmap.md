# Appendix A: Repository Coverage and Roadmap

Every source file under [`src/main/kotlin/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin) is mapped to a dedicated section, documented as a structural variant of an existing problem, or classified as supporting infrastructure. The complete one-to-one mapping is maintained in the [Repository Coverage Index](appendix-repo-coverage-index.md).

## Edition Additions

Six dedicated sections were added to complete coverage of the repository:

- **Dynamic Connectivity** ([6.35](ch06-graphs/dynamic-connectivity.md)): offline reverse-time Disjoint Set Union converting edge deletions into union operations.
- **Apply Substitutions** ([9.39](ch09-strings/apply-substitutions.md)): placeholder resolution modeled as a directed acyclic dependency graph solved via Kahn's topological sort.
- **KD-Tree** ([14.10](ch14-sorting/kd-tree.md)): axis-alternating spatial binary search tree with branch-and-bound nearest-neighbor pruning.
- **Maximum Overlapping Rectangles** ([17.19](ch17-advanced-graphs/how-many-rectangles-overlap.md)): sweep-line decomposition paired with interval and balanced-tree range queries.
- **Streamer Leaderboard** ([18.25](ch18-design-caches/streamer-leaderboard.md)): score-indexed ordered map of identifier sets supporting dynamic ranking.
- **Serialize and Deserialize N-ary Tree** ([5.36](ch05-trees/serialize-and-deserialize-n-ary-tree.md)): preorder traversal with explicit child-arity encoding.

## Consolidated Variants

Alternative implementations of canonical problems are consolidated under their primary sections, including multiple cache designs under [18.1](ch18-design-caches/lru-cache.md), [18.2](ch18-design-caches/lfu-cache.md), and [18.9](ch18-design-caches/lru-cache-variants.md), Kosaraju and Tarjan strongly connected component algorithms under [6.7](ch06-graphs/strongly-connected-components.md), and permutation generation variants under [12.11](ch12-backtracking/permutations-ii.md).

## Future Expansion Areas

1. **Range Query Data Structures:** Dedicated chapter expanding static, iterative, and dynamic segment trees, Fenwick trees, and order-statistic trees beyond the survey in [14.8](ch14-sorting/segment-tree-and-fenwick.md).
2. **Formal Lexical and Expression Parsing:** Unified recursive-descent and shunting-yard treatment across calculator and numeric-validation problems.
3. **Computational Geometry:** Expanded coverage of convex hulls, line-sweep area unions, and spatial partitioning.
