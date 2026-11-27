import java.util.*;

public class NumberOfMatchingSubsequences {
    private record State(int wordIndex, int charIndex) {}

    /**
     * @param s     the string to match against
     * @param words candidate words
     * @return      number of words that are subsequences of s
     */
    public int numMatchingSubseq(String s, String[] words) {
        @SuppressWarnings("unchecked")
        Deque<State>[] waiting = new ArrayDeque[26];

        for (int i = 0; i < 26; i++) waiting[i] = new ArrayDeque<>();

        for (int i = 0; i < words.length; i++) {     // bucket by first character
            if (!words[i].isEmpty()) waiting[words[i].charAt(0) - 'a'].add(new State(i, 0));
        }

        int count = 0;

        for (char c : s.toCharArray()) {
            Deque<State> bucket = waiting[c - 'a'];
            int size = bucket.size();                // snapshot: only words waiting BEFORE this char

            for (int k = 0; k < size; k++) {
                State st = bucket.poll();
                int nextIdx = st.charIndex() + 1;
                if (nextIdx == words[st.wordIndex()].length()) {
                    count++;                         // word fully matched
                } else {
                    char next = words[st.wordIndex()].charAt(nextIdx);
                    waiting[next - 'a'].add(new State(st.wordIndex(), nextIdx));
                }
            }
        }

        return count;
    }
}
