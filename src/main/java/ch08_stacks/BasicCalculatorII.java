public class BasicCalculatorII {
    /**
     * @param s expression with + - * / (no parentheses)
     * @return  the evaluated value
     */
    public int calculate(String s) {
        int current = 0, result = 0, last = 0;
        char op = '+';

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (Character.isDigit(c)) {
                current = current * 10 + (c - '0');
            }
            if ((!Character.isDigit(c) && c != ' ') || i == s.length() - 1) {
                switch (op) {
                    case '+': result += last; last = current; break;
                    case '-': result += last; last = -current; break;
                    case '*': last *= current; break;
                    case '/': last /= current; break;
                }
                op = c;
                current = 0;
            }
        }

        return result + last;
    }
}
