import java.util.*;

public class LeaderboardOrderedStatisticsTree {
    private static class Node {
        int score;
        String id;
        Node left, right;
        int size = 1;

        Node(int score, String id) {
            this.score = score;
            this.id = id;
        }
    }

    private final Map<String, Integer> scores = new HashMap<>();
    private Node root;

    public void updateScore(String id, int newScore) {
        Integer oldScore = scores.get(id);
        if (oldScore != null) {
            root = delete(root, oldScore, id);
        }
        scores.put(id, newScore);
        root = insert(root, newScore, id);
    }

    public String getStreamerAtRank(int k) {
        return findKthLargest(root, k);
    }

    private int sizeOf(Node node) { return node == null ? 0 : node.size; }

    private int compareKey(int scoreA, String idA, int scoreB, String idB) {
        if (scoreA != scoreB) return Integer.compare(scoreA, scoreB);
        return idA.compareTo(idB);
    }

    private Node insert(Node node, int score, String id) {
        if (node == null) return new Node(score, id);

        if (compareKey(score, id, node.score, node.id) < 0) {
            node.left = insert(node.left, score, id);
        } else {
            node.right = insert(node.right, score, id);
        }
        node.size = sizeOf(node.left) + sizeOf(node.right) + 1;
        return node;
    }

    private Node delete(Node node, int score, String id) {
        if (node == null) return null;

        int cmp = compareKey(score, id, node.score, node.id);
        if (cmp < 0) {
            node.left = delete(node.left, score, id);
        } else if (cmp > 0) {
            node.right = delete(node.right, score, id);
        } else {
            if (node.left == null) return node.right;
            if (node.right == null) return node.left;

            Node succ = minNode(node.right);
            node.score = succ.score;
            node.id = succ.id;
            node.right = delete(node.right, succ.score, succ.id);
        }
        node.size = sizeOf(node.left) + sizeOf(node.right) + 1;
        return node;
    }

    private Node minNode(Node node) {
        while (node.left != null) node = node.left;
        return node;
    }

    private String findKthLargest(Node node, int k) {
        if (node == null || k <= 0 || k > node.size) return null;

        int rightSize = sizeOf(node.right);
        if (k == rightSize + 1) return node.id;
        if (k <= rightSize) return findKthLargest(node.right, k);
        return findKthLargest(node.left, k - rightSize - 1);
    }
}
