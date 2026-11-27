public class MaximumValueAfterInsertion {
    /**
     * @param n number string
     * @param x digit to insert
     * @return  maximized string
     */
    public String maxValue(String n, int x) {
        boolean negative = n.charAt(0) == '-';
        char xc = (char) ('0' + x);

        int index = n.length();
        int start = negative ? 1 : 0;

        for (int i = start; i < n.length(); i++) {
            boolean better = negative ? n.charAt(i) > xc : n.charAt(i) < xc;
            if (better) {
                index = i;
                break;
            }
        }

        return n.substring(0, index) + xc + n.substring(index);
    }
}
