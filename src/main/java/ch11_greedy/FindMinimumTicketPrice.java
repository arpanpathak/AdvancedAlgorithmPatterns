public class FindMinimumTicketPrice {
    /**
     * @param departure    departure costs by day
     * @param returnPrices return costs by day
     * @return             minimum total trip cost
     */
    public int findMinimumTicketCost(int[] departure, int[] returnPrices) {
        int minReturn = Integer.MAX_VALUE, minCost = Integer.MAX_VALUE;

        for (int i = returnPrices.length - 1; i >= 0; i--) {
            minReturn = Math.min(minReturn, returnPrices[i]);
            minCost = Math.min(minCost, departure[i] + minReturn);
        }

        return minCost;
    }
}
