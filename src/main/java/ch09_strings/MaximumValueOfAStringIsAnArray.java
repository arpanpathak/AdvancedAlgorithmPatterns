public class MaximumValueOfAStringIsAnArray {
    public int maximumValue(String[] strs) {
        int maxVal = 0;

        for (String s : strs) {
            maxVal = Math.max(maxVal, evaluate(s));
        }

        return maxVal;
    }

    private int evaluate(String s) {
        int acc = 0;

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c < '0' || c > '9') {
                return s.length();
            }
            acc = acc * 10 + (c - '0');
        }

        return acc;
    }
}
