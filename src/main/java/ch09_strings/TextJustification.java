import java.util.*;

public class TextJustification {
    /**
     * @param words    words to format
     * @param maxWidth line width
     * @return         justified lines
     */
    public List<String> fullJustify(String[] words, int maxWidth) {
        List<String> result = new ArrayList<>();
        List<String> line = new ArrayList<>();
        int length = 0;

        for (String word : words) {
            if (length + word.length() + line.size() > maxWidth) {
                result.add(justify(line, length, maxWidth, false));
                line.clear();
                length = 0;
            }
            line.add(word);
            length += word.length();
        }
        result.add(justify(line, length, maxWidth, true));
        return result;
    }

    private String justify(List<String> words, int len, int max, boolean last) {
        int spaces = max - len;
        int gaps = words.size() - 1;

        if (last || gaps == 0) {
            String joined = String.join(" ", words);

            while (joined.length() < max) joined += " ";
            return joined;
        }

        int base = spaces / gaps, extra = spaces % gaps;
        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < words.size(); i++) {
            sb.append(words.get(i));
            if (i < gaps) {
                for (int s = 0; s < base + (i < extra ? 1 : 0); s++) sb.append(' ');
            }
        }

        return sb.toString();
    }
}
