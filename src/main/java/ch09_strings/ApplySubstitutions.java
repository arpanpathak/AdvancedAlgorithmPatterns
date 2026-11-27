import java.util.*;

class ApplySubstitutions {
    /**
     * @param replacements [key, value] pairs; values may contain %X% placeholders
     * @param text         the string to substitute into
     * @return             text with all placeholders fully resolved
     */
    public String applySubstitutions(List<List<String>> replacements, String text) {
        Map<String, String> value = new HashMap<>();
        Map<String, List<String>> adj = new HashMap<>();
        Map<String, Integer> indeg = new HashMap<>();

        for (List<String> r : replacements) {
            value.put(r.get(0), r.get(1));
            indeg.putIfAbsent(r.get(0), 0);
            adj.computeIfAbsent(r.get(0), k -> new ArrayList<>());
        }

        for (List<String> r : replacements) {
            String v = r.get(1);

            for (int i = 0; i + 2 < v.length(); i++) {
                if (v.charAt(i) == '%' && v.charAt(i + 2) == '%') {
                    String dep = String.valueOf(v.charAt(i + 1));
                    adj.computeIfAbsent(dep, k -> new ArrayList<>()).add(r.get(0));
                    indeg.put(r.get(0), indeg.get(r.get(0)) + 1);
                }
            }
        }

        Queue<String> q = new LinkedList<>();

        for (Map.Entry<String, Integer> e : indeg.entrySet())
            if (e.getValue() == 0) q.add(e.getKey());

        while (!q.isEmpty()) {
            String node = q.poll();
            String v = value.get(node);
            StringBuilder sb = new StringBuilder();

            for (int i = 0; i < v.length(); i++) {
                if (i + 2 < v.length() && v.charAt(i) == '%' && v.charAt(i + 2) == '%') {
                    String dep = String.valueOf(v.charAt(i + 1));
                    sb.append(value.getOrDefault(dep, "%" + dep + "%"));
                    i += 2;
                } else {
                    sb.append(v.charAt(i));
                }
            }
            value.put(node, sb.toString());

            for (String dep : adj.getOrDefault(node, List.of())) {
                indeg.put(dep, indeg.get(dep) - 1);
                if (indeg.get(dep) == 0) q.add(dep);
            }
        }

        StringBuilder out = new StringBuilder();

        for (int i = 0; i < text.length(); i++) {
            if (i + 2 < text.length() && text.charAt(i) == '%' && text.charAt(i + 2) == '%') {
                String key = String.valueOf(text.charAt(i + 1));
                out.append(value.getOrDefault(key, "%" + key + "%"));
                i += 2;
            } else {
                out.append(text.charAt(i));
            }
        }

        return out.toString();
    }
}
