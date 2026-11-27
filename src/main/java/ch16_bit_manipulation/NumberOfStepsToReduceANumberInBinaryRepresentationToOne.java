public class NumberOfStepsToReduceANumberInBinaryRepresentationToOne {
    /**
     * @param s binary number string
     * @return  steps to reduce to 1
     */
    public int numSteps(String s) {
        int steps = 0, carry = 0;

        for (int i = s.length() - 1; i > 0; i--) {
            int digit = (s.charAt(i) - '0') + carry;

            if (digit % 2 == 1) { steps += 2; carry = 1; }
            else steps += 1;
        }

        return steps + carry;
    }
}
