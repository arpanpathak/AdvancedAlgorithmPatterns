public class RecoverATreeFromPreorder {
    private String s;
    private int index = 0;

    private TreeNode build(int depth) {
        if (index >= s.length()) return null;

        int dashes = 0;

        while (index < s.length() && s.charAt(index) == '-') { dashes++; index++; }

        if (dashes != depth) {
            index -= dashes;                    // rewind
            return null;
        }

        int value = 0;

        while (index < s.length() && Character.isDigit(s.charAt(index))) {
            value = value * 10 + (s.charAt(index++) - '0');
        }

        TreeNode node = new TreeNode(value);
        node.left = build(depth + 1);
        node.right = build(depth + 1);
        return node;
    }

    /**
     * @param traversal preorder-with-dashes string
     * @return          the rebuilt tree root
     */
    public TreeNode recoverFromPreorder(String traversal) {
        s = traversal;
        index = 0;
        return build(0);
    }
}
