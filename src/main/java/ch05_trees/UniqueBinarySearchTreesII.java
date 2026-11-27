import java.util.*;

public class UniqueBinarySearchTreesII {
    private List<TreeNode> construct(int start, int end) {
        List<TreeNode> result = new ArrayList<>();

        if (start > end) { result.add(null); return result; }

        for (int root = start; root <= end; root++) {
            for (TreeNode left : construct(start, root - 1)) {
                for (TreeNode right : construct(root + 1, end)) {
                    TreeNode node = new TreeNode(root);
                    node.left = left;
                    node.right = right;
                    result.add(node);
                }
            }
        }

        return result;
    }

    /**
     * @param n node count
     * @return  all BSTs with nodes 1..n
     */
    public List<TreeNode> generateTrees(int n) {
        if (n == 0) return Collections.emptyList();
        return construct(1, n);
    }
}
