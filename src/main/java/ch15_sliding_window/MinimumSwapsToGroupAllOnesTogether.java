public class MinimumSwapsToGroupAllOnesTogether {
    public int minSwaps(int[] data) {
        int totalOnes = 0;

        for (int bit : data) {
            totalOnes += bit;
        }

        if (totalOnes == 0 || totalOnes == data.length) {
            return 0;
        }

        int currentOnes = 0;

        for (int i = 0; i < totalOnes; i++) {
            currentOnes += data[i];
        }

        int maxOnes = currentOnes;

        for (int i = totalOnes; i < data.length; i++) {
            currentOnes += data[i] - data[i - totalOnes];
            maxOnes = Math.max(maxOnes, currentOnes);
        }

        return totalOnes - maxOnes;
    }
}
