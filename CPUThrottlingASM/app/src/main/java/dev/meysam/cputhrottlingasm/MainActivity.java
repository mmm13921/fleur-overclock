package dev.meysam.cputhrottlingasm;

import android.app.Activity;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.text.InputType;

import java.util.Locale;

public class MainActivity extends Activity {
    static { System.loadLibrary("cpubench"); }

    private TextView output;
    private EditText threadInput;
    private Button start;

    // Returns: [assembly iterations, elapsed nanoseconds, active native workers]
    private native long[] runAssembly(int requestedThreads, long durationMs);
    private native long runNativeC(long durationMs);

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(28, 28, 28, 24);
        scroll.addView(root);

        TextView title = new TextView(this);
        title.setText("CPU Throttling Test");
        title.setTextSize(25);
        title.setGravity(Gravity.CENTER);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("ARM64 Assembly benchmark");
        subtitle.setTextSize(14);
        subtitle.setGravity(Gravity.CENTER);
        root.addView(subtitle);

        TextView threadLabel = new TextView(this);
        threadLabel.setText("Thread count (1 - 10000)");
        threadLabel.setTextSize(16);
        threadLabel.setPadding(0, 28, 0, 8);
        root.addView(threadLabel);

        threadInput = new EditText(this);
        threadInput.setSingleLine(true);
        threadInput.setInputType(InputType.TYPE_CLASS_NUMBER);
        threadInput.setText("1");
        threadInput.setTextSize(20);
        root.addView(threadInput);

        TextView note = new TextView(this);
        note.setText("The requested count is distributed over a safe native worker pool. Active workers are capped by device CPU capacity.");
        note.setTextSize(12);
        note.setPadding(0, 8, 0, 12);
        root.addView(note);

        start = new Button(this);
        start.setText("START TEST");
        root.addView(start);

        output = new TextView(this);
        output.setTextSize(16);
        output.setPadding(0, 24, 0, 0);
        output.setText("Ready");
        root.addView(output);

        start.setOnClickListener(v -> runTest());
        setContentView(scroll);
    }

    private void runTest() {
        String raw = threadInput.getText().toString().trim();
        int requested;
        try {
            requested = Integer.parseInt(raw);
        } catch (Exception e) {
            threadInput.setError("Enter a number from 1 to 10000");
            return;
        }
        if (requested < 1 || requested > 10000) {
            threadInput.setError("Enter a number from 1 to 10000");
            return;
        }

        start.setEnabled(false);
        threadInput.setEnabled(false);
        output.setText("Running multi-thread Assembly test…");
        final int count = requested;

        new Thread(() -> {
            long[] result = runAssembly(count, 10000);
            long iterations = result != null && result.length > 0 ? result[0] : 0;
            long elapsedNs = result != null && result.length > 1 ? result[1] : 0;
            long active = result != null && result.length > 2 ? result[2] : 0;
            double seconds = elapsedNs > 0 ? elapsedNs / 1_000_000_000.0 : 0.0;
            // The assembly loop executes seven AArch64 instructions per iteration.
            double gips = seconds > 0 ? (iterations * 7.0 / seconds) / 1_000_000_000.0 : 0.0;

            long cStart = SystemClock.elapsedRealtime();
            long cIterations = runNativeC(3000);
            long cElapsed = SystemClock.elapsedRealtime() - cStart;
            double cRate = cElapsed > 0 ? cIterations / (cElapsed / 1000.0) : 0.0;

            String resultText = String.format(Locale.US,
                    "Requested threads: %d\nActive workers: %d\n\n"
                    + "Assembly GIPS: %.4f\nAssembly iterations: %,d\nElapsed: %.2f s\n\n"
                    + "Native C: %,.0f iterations/s\nC test time: %d ms\n\nTest complete",
                    count, active, gips, iterations, seconds, cRate, cElapsed);
            runOnUiThread(() -> {
                output.setText(resultText);
                start.setEnabled(true);
                threadInput.setEnabled(true);
            });
        }).start();
    }
}
