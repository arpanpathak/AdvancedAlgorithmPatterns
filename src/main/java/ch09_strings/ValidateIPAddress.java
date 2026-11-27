public class ValidateIPAddress {
    /**
     * @param queryIP candidate IP string
     * @return        "IPv4", "IPv6", or "Neither"
     */
    public String validIPAddress(String queryIP) {
        if (isIPv4(queryIP)) return "IPv4";
        if (isIPv6(queryIP)) return "IPv6";
        return "Neither";
    }

    private boolean isIPv4(String ip) {
        String[] parts = ip.split("\\.", -1);          // -1 keeps trailing empty segments
        if (parts.length != 4) return false;

        for (String p : parts) {
            if (p.isEmpty() || p.length() > 3) return false;
            if (p.length() > 1 && p.charAt(0) == '0') return false;   // no leading zeros
            for (char c : p.toCharArray()) if (!Character.isDigit(c)) return false;
            try {
                if (Integer.parseInt(p) > 255) return false;
            } catch (NumberFormatException e) {
                return false;                          // overflow (very long segment)
            }
        }

        return true;
    }

    private boolean isIPv6(String ip) {
        String[] parts = ip.split(":", -1);
        if (parts.length != 8) return false;

        for (String p : parts) {
            if (p.length() < 1 || p.length() > 4) return false;
            for (char c : p.toLowerCase().toCharArray()) {
                boolean hex = (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f');
                if (!hex) return false;
            }
        }

        return true;
    }
}
