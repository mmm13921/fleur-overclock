package com.example.rootmanager;

import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ScrollView;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends AppCompatActivity {

    private TextView statusText;
    private TextView outputText;
    private EditText commandInput;
    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final Handler handler = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        statusText = findViewById(R.id.statusText);
        outputText = findViewById(R.id.outputText);
        commandInput = findViewById(R.id.commandInput);
        Button checkButton = findViewById(R.id.checkButton);
        Button requestButton = findViewById(R.id.requestButton);
        Button runButton = findViewById(R.id.runButton);

        checkButton.setOnClickListener(v -> checkRoot());
        requestButton.setOnClickListener(v -> requestRoot());
        runButton.setOnClickListener(v -> runCommand());

        checkRoot();
    }

    private void checkRoot() {
        appendOutput("Checking for root access...\n");
        executor.execute(() -> {
            boolean suExists = RootUtils.isSuAvailable();
            boolean canExecute = RootUtils.canExecuteSu();
            String deviceInfo = RootUtils.getDeviceInfo();
            handler.post(() -> {
                statusText.setText(canExecute ? "ROOT ACCESS GRANTED" : (suExists ? "SU FOUND, BUT ACCESS NOT GRANTED" : "NO ROOT ACCESS"));
                statusText.setTextColor(getResources().getColor(canExecute ? android.R.color.holo_green_dark : android.R.color.holo_red_dark));
                appendOutput("su binary available: " + suExists + "\n");
                appendOutput("su executable: " + canExecute + "\n");
                appendOutput("Device: " + deviceInfo + "\n");
            });
        });
    }

    private void requestRoot() {
        appendOutput("Requesting root access...\n");
        executor.execute(() -> {
            String result = RootUtils.executeSu("id");
            handler.post(() -> {
                appendOutput("Result: " + result + "\n");
                checkRoot();
            });
        });
    }

    private void runCommand() {
        String command = commandInput.getText().toString().trim();
        if (command.isEmpty()) return;
        appendOutput("$ " + command + "\n");
        executor.execute(() -> {
            String result = RootUtils.executeSu(command);
            handler.post(() -> appendOutput(result + "\n"));
        });
    }

    private void appendOutput(String text) {
        outputText.append(text);
        ScrollView scroll = findViewById(R.id.outputScroll);
        scroll.post(() -> scroll.fullScroll(View.FOCUS_DOWN));
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        executor.shutdownNow();
    }
}
