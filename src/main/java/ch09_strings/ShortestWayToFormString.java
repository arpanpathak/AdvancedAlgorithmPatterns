public class ShortestWayToFormString {
    /**
     * @param source source string
     * @param target target string
     * @return       min subsequence copies or -1
     */
    public int shortestWay(String source, String target) {
        boolean[] present = new boolean[26];

        for (char c : source.toCharArray()) present[c - 'a'] = true;

        for (char c : target.toCharArray()) {
            if (!present[c - 'a']) return -1;
        }

        int count = 0, ti = 0;

        while (ti < target.length()) {
            count++;
            int si = 0;

            while (ti < target.length() && si < source.length()) {
                if (source.charAt(si) == target.charAt(ti)) ti++;
                si++;
            }
        }

        return count;
    }
}
