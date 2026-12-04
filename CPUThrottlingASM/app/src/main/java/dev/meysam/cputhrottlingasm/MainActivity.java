package dev.meysam.cputhrottlingasm;

import android.app.Activity;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

public class MainActivity extends Activity {
    static { System.loadLibrary("cpubench"); }
    private TextView output;
    private native long runAssembly(long durationMs);
    private native long runNativeC(long durationMs);

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(28, 32, 28, 24);
        scroll.addView(root);

        TextView title = new TextView(this);
        title.setText("CPU Throttling Test");
        title.setTextSize(25);
        title.setGravity(Gravity.CENTER);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("ARM64 Assembly / Native C benchmark");
        subtitle.setTextSize(14);
        subtitle.setGravity(Gravity.CENTER);
        root.addView(subtitle);

        Button start = new Button(this);
        start.setText("START TEST");
        root.addView(start);

        output = new TextView(this);
        output.setTextSize(16);
        output.setPadding(0, 24, 0, 0);
        output.setText("Ready");
        root.addView(output);

        TextView sensors = new TextView(this);
        sensors.setTextSize(14);
        sensors.setPadding(0, 28, 0, 0);
        sensors.setText("Thermal sensor readings are not enabled in this build.");
        root.addView(sensors);

        start.setOnClickListener(v -> runTest(start));
        setContentView(scroll);
    }

    private void runTest(Button button) {
        button.setEnabled(false);
        output.setText("Running benchmark…");
        new Thread(() -> {
            long asmStart = SystemClock.elapsedRealtime();
            long asm = runAssembly(3000);
            long asmTime = SystemClock.elapsedRealtime() - asmStart;

            long cStart = SystemClock.elapsedRealtime();
            long c = runNativeC(3000);
            long cTime = SystemClock.elapsedRealtime() - cStart;

            String result = "Assembly result: " + asm + "\nElapsed: " + asmTime + " ms\n\n"
                    + "Native C result: " + c + "\nElapsed: " + cTime + " ms\n\n"
                    + "Test complete";
            runOnUiThread(() -> {
                output.setText(result);
                button.setEnabled(true);
            });
        }).start();
    }
}