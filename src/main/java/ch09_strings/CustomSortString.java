public class CustomSortString {
    /**
     * @param order custom character order
     * @param s     string to sort
     * @return      s sorted by order
     */
    public String customSortString(String order, String s) {
        int[] rank = new int[26];

        for (int i = 0; i < order.length(); i++) rank[order.charAt(i) - 'a'] = i;

        int[] count = new int[26];

        for (char c : s.toCharArray()) count[c - 'a']++;

        StringBuilder sb = new StringBuilder();

        for (char c : order.toCharArray()) {
            while (count[c - 'a']-- > 0) sb.append(c);
        }

        for (char c = 'a'; c <= 'z'; c++) {
            while (count[c - 'a']-- > 0) sb.append(c);
        }

        return sb.toString();
    }
}
