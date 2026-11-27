import java.util.*;

public class CrackingTheSafe {
    private Set<String> visited = new HashSet<>();
    private StringBuilder result = new StringBuilder();
    private int k;

    private void dfs(String prefix) {
        for (int i = 0; i < k; i++) {
            String next = prefix + i;

            if (visited.add(next)) {
                dfs(next.substring(1));
                result.append(i);
            }
        }
    }

    /**
     * @param n password length
     * @param k digit count
     * @return  shortest string with every password
     */
    public String crackSafe(int n, int k) {
        this.k = k;
        visited.clear();
        result.setLength(0);

        String start = "0".repeat(Math.max(0, n - 1));
        dfs(start);

        return result.toString() + start;
    }
}
