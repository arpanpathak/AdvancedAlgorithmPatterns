public class ClosestBinarySearchTreeValue {
    public int closestValue(TreeNode root, double target) {
        int closest = root.val;
        TreeNode current = root;

        while (current != null) {
            int val = current.val;
            double currDist = Math.abs(val - target);
            double bestDist = Math.abs(closest - target);

            if (currDist < bestDist || (currDist == bestDist && val < closest)) {
                closest = val;
            }

            current = (target < val) ? current.left : current.right;
        }

        return closest;
    }
}
