package com.example.rootmanager;

import java.io.BufferedReader;
import java.io.DataOutputStream;
import java.io.InputStreamReader;

public final class RootUtils {

    private RootUtils() {}

    private static final String[] SU_PATHS = {
            "/system/bin/su",
            "/system/xbin/su",
            "/sbin/su",
            "/su/bin/su",
            "/system/sbin/su",
            "/vendor/bin/su",
            "/data/local/su",
            "/data/local/bin/su",
            "/data/local/xbin/su"
    };

    public static boolean isSuAvailable() {
        for (String path : SU_PATHS) {
            if (new java.io.File(path).exists()) return true;
        }
        return whichSu() != null;
    }

    public static boolean canExecuteSu() {
        Process process = null;
        try {
            process = Runtime.getRuntime().exec("su -c id");
            BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
            String line = reader.readLine();
            int exit = process.waitFor();
            return exit == 0 && line != null && line.contains("uid=0");
        } catch (Exception e) {
            return false;
        } finally {
            if (process != null) process.destroy();
        }
    }

    public static String executeSu(String command) {
        Process process = null;
        DataOutputStream os = null;
        BufferedReader reader = null;
        try {
            process = Runtime.getRuntime().exec("su");
            os = new DataOutputStream(process.getOutputStream());
            reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
            os.writeBytes(command + "\n");
            os.writeBytes("exit\n");
            os.flush();
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                sb.append(line).append("\n");
            }
            int exit = process.waitFor();
            if (exit != 0 && sb.length() == 0) {
                sb.append("Command failed with exit code ").append(exit);
            }
            return sb.toString().trim();
        } catch (Exception e) {
            return "Error: " + e.getMessage();
        } finally {
            try { if (os != null) os.close(); } catch (Exception ignored) {}
            try { if (reader != null) reader.close(); } catch (Exception ignored) {}
            if (process != null) process.destroy();
        }
    }

    public static String getDeviceInfo() {
        return android.os.Build.MANUFACTURER + " " + android.os.Build.MODEL +
                " (Android " + android.os.Build.VERSION.RELEASE + ")";
    }

    private static String whichSu() {
        try {
            Process p = Runtime.getRuntime().exec(new String[]{"which", "su"});
            BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream()));
            String line = r.readLine();
            p.waitFor();
            if (line != null && !line.isEmpty()) return line.trim();
        } catch (Exception ignored) {}
        return null;
    }
}
