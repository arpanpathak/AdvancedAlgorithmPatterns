import java.util.*;

public class VerticalOrderTraversalOfABinaryTree {
    private record Entry(TreeNode node, int row, int col) {}

    public List<List<Integer>> verticalTraversal(TreeNode root) {
        List<List<Integer>> result = new ArrayList<>();
        if (root == null) return result;

        Map<Integer, List<int[]>> columnTable = new HashMap<>();
        int minCol = 0;
        int maxCol = 0;

        Deque<Entry> queue = new ArrayDeque<>();
        queue.offer(new Entry(root, 0, 0));

        while (!queue.isEmpty()) {
            Entry cur = queue.poll();
            columnTable
                .computeIfAbsent(cur.col(), k -> new ArrayList<>())
                .add(new int[]{cur.row(), cur.node().val});

            minCol = Math.min(minCol, cur.col());
            maxCol = Math.max(maxCol, cur.col());

            if (cur.node().left != null) {
                queue.offer(new Entry(cur.node().left, cur.row() + 1, cur.col() - 1));
            }
            if (cur.node().right != null) {
                queue.offer(new Entry(cur.node().right, cur.row() + 1, cur.col() + 1));
            }
        }

        for (int col = minCol; col <= maxCol; col++) {
            List<int[]> items = columnTable.get(col);
            items.sort((a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
            List<Integer> columnValues = new ArrayList<>(items.size());

            for (int[] item : items) {
                columnValues.add(item[1]);
            }
            result.add(columnValues);
        }

        return result;
    }
}
