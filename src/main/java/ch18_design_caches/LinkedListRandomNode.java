import java.util.*;

public class LinkedListRandomNode {
    private final ListNode head;

    public LinkedListRandomNode(ListNode head) { this.head = head; }

    /**
     * @return a uniformly random node value
     */
    public int getRandom() {
        int count = 0, result = 0;
        ListNode ptr = head;

        while (ptr != null) {
            count++;
            if (new Random().nextInt(count) == 0) result = ptr.val;
            ptr = ptr.next;
        }

        return result;
    }
}
