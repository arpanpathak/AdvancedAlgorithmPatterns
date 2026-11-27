public class CountAndSay {
    /**
     * @param n term index (1-based)
     * @return  the n-th count-and-say term
     */
    public String countAndSay(int n) {
        String result = "1";

        for (int step = 1; step < n; step++) {
            StringBuilder next = new StringBuilder();
            int count = 1;

            for (int i = 1; i < result.length(); i++) {
                if (result.charAt(i) == result.charAt(i - 1)) count++;
                else {
                    next.append(count).append(result.charAt(i - 1));
                    count = 1;
                }
            }
            next.append(count).append(result.charAt(result.length() - 1));   // flush
            result = next.toString();
        }

        return result;
    }
}
