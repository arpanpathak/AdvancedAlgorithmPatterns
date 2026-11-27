import java.util.*;

public class CopyListWithRandomPointer {
    static class Node {
        int val;
        Node next, random;
        Node(int v) { val = v; }
    }

    /**
     * @param head list head
     * @return     deep copy with all pointers mirrored
     */
    public Node copyRandomList(Node head) {
        if (head == null) return null;

        Map<Node, Node> map = new HashMap<>();

        for (Node cur = head; cur != null; cur = cur.next) {
            map.put(cur, new Node(cur.val));
        }

        for (Node cur = head; cur != null; cur = cur.next) {
            map.get(cur).next = map.get(cur.next);
            map.get(cur).random = map.get(cur.random);
        }

        return map.get(head);
    }
}
