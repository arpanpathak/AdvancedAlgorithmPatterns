public class ExcelSheetColumnNumber {
    /**
     * @param columnTitle column title
     * @return            column number
     */
    public int titleToNumber(String columnTitle) {
        int result = 0;

        for (char c : columnTitle.toCharArray()) {
            result = result * 26 + (c - 'A' + 1);
        }

        return result;
    }
}
