import java.util.*;

public class RestoreIPAddresses {
    /**
     * @param s digit string
     * @return  all valid IP addresses obtainable by inserting dots
     */
    public List<String> restoreIpAddresses(String s) {
        List<String> result = new ArrayList<>();
        dfs(0, s, new ArrayList<>(), result);
        return result;
    }

    private void dfs(int i, String s, List<String> path, List<String> result) {
        if (path.size() == 4) {                          // four segments placed
            if (i == s.length()) {                       // ...and all digits used: complete
                result.add(String.join(".", path));
            }

            return;                                      // 4 segments but digits remain: prune
        }

        for (int len = 1; len <= 3; len++) {
            if (i + len > s.length()) continue;
            String seg = s.substring(i, i + len);

            if ((seg.length() > 1 && seg.charAt(0) == '0')      // leading zero
                || Integer.parseInt(seg) > 255) continue;       // out of range

            path.add(seg);
            dfs(i + len, s, path, result);
            path.remove(path.size() - 1);                // undo
        }
    }
}
