import java.util.HashMap;
import java.util.Map;

public class ProgrammerString {
    public int findNonProgrammerStringSections(String t) {
        Map<Character, Integer> targetFreq = new HashMap<>();

        for (char c : "programmer".toCharArray()) {
            targetFreq.merge(c, 1, Integer::sum);
        }

        Map<Character, Integer> windowFreq = new HashMap<>();
        int windowStart = 0;
        int sum = 0;

        for (int i = 0; i < t.length(); i++) {
            char ch = t.charAt(i);
            if (!targetFreq.containsKey(ch)) {
                continue;
            }

            windowFreq.merge(ch, 1, Integer::sum);
            int minWindowLength = Integer.MAX_VALUE;

            while (windowStart <= i && isMatched(targetFreq, windowFreq)) {
                minWindowLength = Math.min(minWindowLength, i - windowStart + 1);

                char startChar = t.charAt(windowStart);
                if (windowFreq.containsKey(startChar)) {
                    int next = windowFreq.get(startChar) - 1;
                    if (next == 0) {
                        windowFreq.remove(startChar);
                    } else {
                        windowFreq.put(startChar, next);
                    }
                }
                windowStart++;
            }

            if (minWindowLength != Integer.MAX_VALUE) {
                sum += minWindowLength;
                windowFreq.clear();
                windowStart = i + 1;
            }
        }

        return t.length() - sum;
    }

    private boolean isMatched(Map<Character, Integer> target, Map<Character, Integer> window) {
        for (Map.Entry<Character, Integer> entry : target.entrySet()) {
            if (window.getOrDefault(entry.getKey(), 0) < entry.getValue()) {
                return false;
            }
        }

        return true;
    }
}
