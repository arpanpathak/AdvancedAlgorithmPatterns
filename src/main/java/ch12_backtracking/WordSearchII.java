import java.util.*;

public class WordSearchII {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        String word = null;
    }

    private int m, n;
    private int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private void dfs(char[][] board, int r, int c, TrieNode node, List<String> result) {
        if (r < 0 || c < 0 || r >= m || c >= n) return;

        char ch = board[r][c];
        if (ch == '#') return;

        TrieNode next = node.children.get(ch);
        if (next == null) return;

        if (next.word != null) {
            result.add(next.word);
            next.word = null;
        }

        board[r][c] = '#';

        for (int[] d : dirs) dfs(board, r + d[0], c + d[1], next, result);
        board[r][c] = ch;
    }

    /**
     * @param board letter grid
     * @param words dictionary
     * @return      all words found on the board
     */
    public List<String> findWords(char[][] board, String[] words) {
        TrieNode root = new TrieNode();

        for (String w : words) {
            TrieNode node = root;

            for (char c : w.toCharArray()) {
                node.children.putIfAbsent(c, new TrieNode());
                node = node.children.get(c);
            }
            node.word = w;
        }

        m = board.length;
        n = board[0].length;
        List<String> result = new ArrayList<>();

        for (int r = 0; r < m; r++)
            for (int c = 0; c < n; c++)
                dfs(board, r, c, root, result);
        return result;
    }
}
