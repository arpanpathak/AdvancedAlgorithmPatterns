import java.util.*;

public class AllNodesDistanceK {
    private Map<TreeNode, TreeNode> parent = new HashMap<>();

    /**
     * @param root   tree root
     * @param target the center node
     * @param k      target distance
     * @return       values of nodes at distance k from target
     */
    public List<Integer> distanceK(TreeNode root, TreeNode target, int k) {
        buildParents(root, null);

        List<Integer> result = new ArrayList<>();
        collect(target, k, new HashSet<>(), result);
        return result;
    }

    private void buildParents(TreeNode node, TreeNode par) {
        if (node == null) return;
        parent.put(node, par);
        buildParents(node.left, node);
        buildParents(node.right, node);
    }

    private void collect(TreeNode node, int k, Set<TreeNode> visited, List<Integer> result) {
        if (node == null || visited.contains(node)) return;
        visited.add(node);

        if (k == 0) { result.add(node.val); return; }
        collect(node.left, k - 1, visited, result);
        collect(node.right, k - 1, visited, result);
        collect(parent.get(node), k - 1, visited, result);
    }
}
