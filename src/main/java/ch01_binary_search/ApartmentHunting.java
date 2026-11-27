import java.util.*;

public class ApartmentHunting {
    /**
     * @param blocks       each block maps amenity name -> presence
     * @param requirements the amenities the apartment must be near
     * @return             index of the optimal block, or -1 if a requirement is missing citywide
     */
    public int findBestBlock(List<Map<String, Boolean>> blocks, List<String> requirements) {
        Map<String, List<Integer>> amenityMap = new HashMap<>();

        for (int i = 0; i < blocks.size(); i++) {
            for (Map.Entry<String, Boolean> e : blocks.get(i).entrySet()) {
                if (e.getValue()) {
                    amenityMap.computeIfAbsent(e.getKey(), k -> new ArrayList<>()).add(i);
                }
            }
        }

        for (String req : requirements) {
            if (!amenityMap.containsKey(req)) return -1;
        }

        int bestBlock = -1, bestScore = Integer.MAX_VALUE;

        for (int i = 0; i < blocks.size(); i++) {
            int score = 0;

            for (String req : requirements) {
                score = Math.max(score, closestDistance(i, amenityMap.get(req)));
            }
            if (score < bestScore) { bestScore = score; bestBlock = i; }
        }

        return bestBlock;
    }

    /**
     * @param blockIndex the block being scored
     * @param blocksWithAmenity sorted list of blocks having the amenity
     * @return           minimum distance to such a block
     */
    private int closestDistance(int blockIndex, List<Integer> blocksWithAmenity) {
        int pos = Collections.binarySearch(blocksWithAmenity, blockIndex);
        if (pos >= 0) return 0;
        int insertPoint = -pos - 1;
        int left = insertPoint > 0 ? blockIndex - blocksWithAmenity.get(insertPoint - 1) : Integer.MAX_VALUE;
        int right = insertPoint < blocksWithAmenity.size() ? blocksWithAmenity.get(insertPoint) - blockIndex : Integer.MAX_VALUE;
        return Math.min(left, right);
    }
}
