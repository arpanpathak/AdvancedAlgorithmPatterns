import java.util.*;

public class RankTeamsByVotes {
    /**
     * @param votes ranked votes
     * @return      final team order
     */
    public String rankTeams(String[] votes) {
        int n = votes[0].length();
        int[][] count = new int[26][n];
        boolean[] present = new boolean[26];

        for (String vote : votes) {
            for (int i = 0; i < n; i++) {
                int c = vote.charAt(i) - 'A';
                present[c] = true;
                count[c][i]++;
            }
        }

        List<Character> teams = new ArrayList<>();

        for (int i = 0; i < 26; i++) if (present[i]) teams.add((char) ('A' + i));

        teams.sort((a, b) -> {
            for (int i = 0; i < n; i++) {
                if (count[a - 'A'][i] != count[b - 'A'][i])
                    return count[b - 'A'][i] - count[a - 'A'][i];
            }

            return a - b;
        });

        StringBuilder sb = new StringBuilder();

        for (char c : teams) sb.append(c);
        return sb.toString();
    }
}
