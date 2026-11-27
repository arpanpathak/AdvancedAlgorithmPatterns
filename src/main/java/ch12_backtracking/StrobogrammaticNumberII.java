import java.util.*;

public class StrobogrammaticNumberII {
    private static final String[][] PAIRS = {
        {"0", "0"}, {"1", "1"}, {"6", "9"}, {"8", "8"}, {"9", "6"}
    };

    private List<String> generate(int n, int current) {
        if (current == 0) return Arrays.asList("");
        if (current == 1) return Arrays.asList("0", "1", "8");

        List<String> result = new ArrayList<>();

        for (String[] pair : PAIRS) {
            if (current == n && pair[0].equals("0")) continue;

            for (String inner : generate(n, current - 2)) {
                result.add(pair[0] + inner + pair[1]);
            }
        }

        return result;
    }

    /**
     * @param n target length
     * @return  all length-n strobogrammatic numbers
     */
    public List<String> findStrobogrammatic(int n) {
        return generate(n, n);
    }
}
