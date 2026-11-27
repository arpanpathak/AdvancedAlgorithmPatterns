import java.util.*;

public class PathSumIII {
    /**
     * @param root      tree root
     * @param targetSum target path sum
     * @return          number of downward paths summing to targetSum
     */
    public int pathSum(TreeNode root, int targetSum) {
        Map<Long, Integer> prefix = new HashMap<>();
        prefix.put(0L, 1);                             // empty prefix

        return dfs(root, 0L, targetSum, prefix);
    }

    private int dfs(TreeNode node, long sum, int target, Map<Long, Integer> prefix) {
        if (node == null) return 0;

        sum += node.val;
        int count = prefix.getOrDefault(sum - target, 0);   // paths ending here with sum == target

        prefix.merge(sum, 1, Integer::sum);                // expose to descendants
        count += dfs(node.left, sum, target, prefix) + dfs(node.right, sum, target, prefix);
        prefix.merge(sum, -1, Integer::sum);               // restore for siblings
        return count;
    }
}
