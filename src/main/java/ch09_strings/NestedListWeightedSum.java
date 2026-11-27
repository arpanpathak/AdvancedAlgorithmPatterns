public class NestedListWeightedSum {
    private int dfs(List<NestedInteger> list, int depth) {
        int sum = 0;

        for (NestedInteger element : list) {
            sum += element.isInteger()
                ? element.getInteger() * depth
                : dfs(element.getList(), depth + 1);
        }

        return sum;
    }

    /**
     * @param nestedList nested integers
     * @return           depth-weighted sum
     */
    public int depthSum(List<NestedInteger> nestedList) {
        return dfs(nestedList, 1);
    }
}
