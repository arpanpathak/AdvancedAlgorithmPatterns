import java.util.*;

class SerializeAndDeserializeNaryTree {
    static class Node {
        public int val;
        public List<Node> children = new ArrayList<>();
        public Node(int val) { this.val = val; }
    }

    static class Codec {
        /**
         * @param root n-ary tree root
         * @return     "val:count,val:count,..." preorder encoding
         */
        public String serialize(Node root) {
            if (root == null) return "";
            StringBuilder sb = new StringBuilder();
            dfs(root, sb);
            return sb.toString();
        }

        private void dfs(Node node, StringBuilder sb) {
            sb.append(node.val).append(':').append(node.children.size());

            for (Node child : node.children) {
                sb.append(',');
                dfs(child, sb);
            }
        }

        /**
         * @param data serialized string
         * @return     reconstructed n-ary tree
         */
        public Node deserialize(String data) {
            if (data.isEmpty()) return null;
            String[] tokens = data.split(",");
            int[] idx = {0};
            return parse(tokens, idx);
        }

        private Node parse(String[] tokens, int[] idx) {
            String[] parts = tokens[idx[0]++].split(":");
            Node node = new Node(Integer.parseInt(parts[0]));
            int count = Integer.parseInt(parts[1]);

            for (int i = 0; i < count; i++) node.children.add(parse(tokens, idx));
            return node;
        }
    }
}
