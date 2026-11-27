import java.util.*;

public class PalindromePartitioning {
    /**
     * @param s input string
     * @return  all partitions of s into palindromic substrings
     */
    public List<List<String>> partition(String s) {
        List<List<String>> result = new ArrayList<>();
        dfs(0, s, new ArrayList<>(), result);
        return result;
    }

    private void dfs(int start, String s, List<String> path, List<List<String>> result) {
        if (start == s.length()) {                   // every character consumed: complete
            result.add(new ArrayList<>(path));
            return;
        }

        for (int end = start; end < s.length(); end++) {
            if (isPalindrome(s, start, end)) {       // only extend with palindromic pieces
                path.add(s.substring(start, end + 1));
                dfs(end + 1, s, path, result);
                path.remove(path.size() - 1);        // undo
            }
        }
    }

    private boolean isPalindrome(String s, int l, int r) {
        while (l < r) {
            if (s.charAt(l++) != s.charAt(r--)) return false;
        }

        return true;
    }
}
