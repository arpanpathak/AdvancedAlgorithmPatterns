public class ConvertBSTToSortedDoublyLinkedList {
    static class Node {
        int val;
        Node left, right;
        Node(int v) { val = v; }
    }

    private Node first = null, last = null;

    private void dfs(Node node) {
        if (node == null) return;

        dfs(node.left);

        if (last != null) {
            last.right = node;
            node.left = last;
        } else {
            first = node;
        }
        last = node;

        dfs(node.right);
    }

    /**
     * @param root BST root
     * @return     head of the sorted circular doubly-linked list
     */
    public Node treeToDoublyList(Node root) {
        if (root == null) return null;
        first = last = null;

        dfs(root);

        first.left = last;
        last.right = first;
        return first;
    }
}
