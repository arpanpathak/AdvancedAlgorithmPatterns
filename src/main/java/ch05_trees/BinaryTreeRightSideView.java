import java.util.*;

public class BinaryTreeRightSideView {
    private final List<Integer> rightSide = new ArrayList<>();

    /**
     * @param root tree root
     * @return     the rightmost value of each level
     */
    public List<Integer> rightSideView(TreeNode root) {
        dfs(root, 0);
        return rightSide;
    }

    private void dfs(TreeNode node, int level) {
        if (node == null) return;
        if (level == rightSide.size()) rightSide.add(node.val);   // first visit to this depth
        dfs(node.right, level + 1);    // right first
        dfs(node.left, level + 1);
    }
}
