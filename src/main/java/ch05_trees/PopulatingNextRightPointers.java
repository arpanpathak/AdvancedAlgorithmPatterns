public class PopulatingNextRightPointers {
    /**
     * @param root tree root
     * @return     root with next pointers filled
     */
    public Node connect(Node root) {
        Node current = root;

        while (current != null) {
            Node nextStart = null, prev = null;
            Node node = current;

            while (node != null) {
                if (node.left != null) {
                    if (prev != null) prev.next = node.left;
                    prev = node.left;
                    if (nextStart == null) nextStart = node.left;
                }
                if (node.right != null) {
                    if (prev != null) prev.next = node.right;
                    prev = node.right;
                    if (nextStart == null) nextStart = node.right;
                }
                node = node.next;
            }
            current = nextStart;
        }

        return root;
    }
}
