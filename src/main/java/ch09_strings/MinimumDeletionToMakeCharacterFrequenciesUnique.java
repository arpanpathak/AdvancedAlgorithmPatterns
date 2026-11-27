import java.util.HashSet;
import java.util.Set;

public class MinimumDeletionToMakeCharacterFrequenciesUnique {
    public int minDeletions(String s) {
        int[] freq = new int[26];

        for (int i = 0; i < s.length(); i++) {
            freq[s.charAt(i) - 'a']++;
        }

        Set<Integer> seen = new HashSet<>();
        int deletions = 0;

        for (int f : freq) {
            int currentFreq = f;

            while (currentFreq > 0 && !seen.add(currentFreq)) {
                currentFreq--;
                deletions++;
            }
        }

        return deletions;
    }
}
