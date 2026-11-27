import java.util.*;

public class Codec {
    /**
     * @param root the root of the binary tree
     * @return     pre-order string with "null," sentinels for missing children
     */
    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        dfs(root, sb);
        return sb.toString();
    }

    private void dfs(TreeNode node, StringBuilder sb) {
        if (node == null) {
            sb.append("null,");
            return;
        }
        sb.append(node.val).append(",");
        dfs(node.left, sb);
        dfs(node.right, sb);
    }

    /**
     * @param data the string produced by serialize
     * @return     the reconstructed tree root
     */
    public TreeNode deserialize(String data) {
        Queue<String> tokens = new LinkedList<>(Arrays.asList(data.split(",")));
        return build(tokens);
    }

    private TreeNode build(Queue<String> tokens) {
        String token = tokens.poll();
        if (token == null || token.equals("null")) return null;
        TreeNode node = new TreeNode(Integer.parseInt(token));
        node.left = build(tokens);
        node.right = build(tokens);
        return node;
    }
}
