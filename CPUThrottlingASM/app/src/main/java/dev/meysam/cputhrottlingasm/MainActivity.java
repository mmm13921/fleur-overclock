package dev.meysam.cputhrottlingasm;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.SystemClock;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Color;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import android.text.InputType;
import java.io.BufferedReader;
import java.io.FileReader;
import java.util.ArrayList;
import java.util.Locale;

public class MainActivity extends Activity {
    static { System.loadLibrary("cpubench"); }
    private native long[] runAssembly(int requestedThreads, long durationMs);
    private native long runNativeC(long durationMs);

    private final int bg=Color.rgb(48,48,48), panel=Color.rgb(225,225,205);
    private TextView timer, maxText, avgText, minText, clockText, status;
    private Button startButton, optionsButton, javaButton;
    private ChartView performanceChart;
    private CpuPanel cpuPanel;
    private EditText threadEdit;
    private int threadCount=1, durationSeconds=300;
    private volatile boolean running=false, stopRequested=false;
    private long startedAt=0;
    private double maxGips=0, minGips=Double.MAX_VALUE, sumGips=0;
    private int samples=0;

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(Color.rgb(45,63,160));
        getWindow().setNavigationBarColor(Color.BLACK);
        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(16,14,16,12);
        root.setBackgroundColor(bg);

        LinearLayout top=new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        startButton=button("START TEST");
        timer=label("00:00:0",22,Color.LTGRAY);
        top.addView(startButton,new LinearLayout.LayoutParams(0,76,1.15f));
        top.addView(timer,new LinearLayout.LayoutParams(0,76,0.85f));
        root.addView(top);

        TextView graphTitle=label("performance over time graph",17,Color.LTGRAY);
        graphTitle.setGravity(Gravity.CENTER);
        root.addView(graphTitle);
        performanceChart=new ChartView(false);
        root.addView(performanceChart,new LinearLayout.LayoutParams(-1,310));

        TextView perf=label("Performance",25,Color.LTGRAY);
        perf.setGravity(Gravity.CENTER);
        root.addView(perf);
        LinearLayout stats=new LinearLayout(this);
        maxText=label("Max -- GIPS",16,Color.rgb(65,180,75));
        avgText=label("Avg -- GIPS",16,Color.rgb(65,180,75));
        minText=label("Min -- GIPS",16,Color.rgb(65,180,75));
        stats.addView(maxText,new LinearLayout.LayoutParams(0,-2,1));
        stats.addView(avgText,new LinearLayout.LayoutParams(0,-2,1));
        stats.addView(minText,new LinearLayout.LayoutParams(0,-2,1));
        root.addView(stats);

        TextView hint=label("At least 5 min is necessary for CPU throttling analysis",14,Color.LTGRAY);
        hint.setGravity(Gravity.CENTER);
        root.addView(hint);

        TextView cpuTitle=label("CPU Monitor",18,Color.LTGRAY);
        cpuTitle.setGravity(Gravity.CENTER);
        root.addView(cpuTitle);
        cpuPanel=new CpuPanel();
        root.addView(cpuPanel,new LinearLayout.LayoutParams(-1,330));
        clockText=label("MAX CPU CLOCK: --",15,Color.rgb(65,200,75));
        root.addView(clockText);

        LinearLayout actions=new LinearLayout(this);
        javaButton=button("TEST JAVA/C");
        optionsButton=button("OPTIONS");
        actions.addView(javaButton,new LinearLayout.LayoutParams(0,76,1));
        actions.addView(optionsButton,new LinearLayout.LayoutParams(0,58,1));
        root.addView(actions);
        Button help=button("HELP/INSTRUCTIONS");
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(-1,72);
        hp.setMargins(24,18,24,0);
        root.addView(help,hp);

        status=label("Ready",13,Color.LTGRAY);
        status.setGravity(Gravity.CENTER);
        root.addView(status);
        ScrollView scroll=new ScrollView(this);
        scroll.addView(root);
        setContentView(scroll);

        startButton.setOnClickListener(v->{ if(running) stopRequested=true; else startTest(); });
        optionsButton.setOnClickListener(v->showOptions());
        javaButton.setOnClickListener(v->runCtest());
        help.setOnClickListener(v->new AlertDialog.Builder(this).setTitle("HELP / INSTRUCTIONS")
          .setMessage("START TEST runs the ARM64 Assembly workload and records performance every 10 seconds. A 5-minute run is recommended for thermal throttling analysis. OPTIONS changes requested thread count and test duration. GIPS is the estimated billions of executed Assembly instructions per second.")
          .setPositiveButton("OK",null).show());
    }

    private TextView label(String s,int size,int color){
        TextView t=new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color); return t;
    }
    private Button button(String s){
        Button b=new Button(this); b.setText(s); b.setTextSize(19); b.setMinHeight(72); b.setMinimumHeight(72); b.setPadding(18,12,18,12); b.setAllCaps(false); b.setGravity(Gravity.CENTER); return b;
    }
    private void showOptions(){
        LinearLayout box=new LinearLayout(this); box.setPadding(24,8,24,0); box.setOrientation(LinearLayout.VERTICAL);
        EditText threads=new EditText(this); threads.setInputType(InputType.TYPE_CLASS_NUMBER); threads.setSingleLine(true); threads.setText(""+threadCount);
        EditText minutes=new EditText(this); minutes.setInputType(InputType.TYPE_CLASS_NUMBER); minutes.setSingleLine(true); minutes.setText(""+(durationSeconds/60));
        box.addView(label("Requested threads (1–10000)",15,Color.DKGRAY)); box.addView(threads);
        box.addView(label("Test duration in minutes (minimum 5)",15,Color.DKGRAY)); box.addView(minutes);
        new AlertDialog.Builder(this).setTitle("OPTIONS").setView(box)
          .setNegativeButton("CANCEL",null).setPositiveButton("SAVE",(d,w)->{
            try { int n=Integer.parseInt(threads.getText().toString()); int m=Integer.parseInt(minutes.getText().toString());
              if(n<1||n>10000||m<5||m>60) throw new Exception();
              threadCount=n; durationSeconds=m*60; status.setText("Threads: "+n+" | Duration: "+m+" min");
            } catch(Exception e){ Toast.makeText(this,"Threads: 1–10000, duration: 5–60 min",Toast.LENGTH_LONG).show(); }
          }).show();
    }

    private void startTest(){
        running=true; stopRequested=false; startedAt=SystemClock.elapsedRealtime();
        maxGips=0; minGips=Double.MAX_VALUE; sumGips=0; samples=0;
        performanceChart.clear();
        startButton.setText("STOP TEST"); javaButton.setEnabled(false); optionsButton.setEnabled(false);
        status.setText("Assembly benchmark running | "+threadCount+" requested threads");
        new Thread(()->{
          int elapsed=0;
          while(elapsed<durationSeconds && !stopRequested){
            long[] r=runAssembly(threadCount,10000);
            if(r==null||r.length<3||r[1]<=0) break;
            double seconds=r[1]/1e9;
            // Seven instructions in the measured AArch64 loop body.
            double gips=(r[0]*7.0/seconds)/1e9;
            elapsed=(int)((SystemClock.elapsedRealtime()-startedAt)/1000);
            final double value=gips; final int sec=elapsed;
            maxGips=Math.max(maxGips,gips); minGips=Math.min(minGips,gips); sumGips+=gips; samples++;
            performanceChart.add(value);
            final String tm=String.format(Locale.US,"%02d:%02d:%02d",sec/3600,(sec/60)%60,sec%60);
            final double avg=sumGips/samples;
            final String maxS=String.format(Locale.US,"Max %.3f GIPS",maxGips);
            final String avgS=String.format(Locale.US,"Avg %.3f GIPS",avg);
            final String minS=String.format(Locale.US,"Min %.3f GIPS",minGips);
            runOnUiThread(()->{
              timer.setText(tm); maxText.setText(maxS); avgText.setText(avgS); minText.setText(minS);
              cpuPanel.invalidate();
            });
          }
          runOnUiThread(()->{
            running=false; startButton.setText("START TEST"); javaButton.setEnabled(true); optionsButton.setEnabled(true);
            status.setText(stopRequested?"Test stopped":"Test complete");
          });
        }).start();
    }

    private void runCtest(){
        javaButton.setEnabled(false); status.setText("Running Native C test…");
        new Thread(()->{ long n=runNativeC(10000); runOnUiThread(()->{
          status.setText(String.format(Locale.US,"Native C: %,d iterations / 10 sec",n)); javaButton.setEnabled(true);
        }); }).start();
    }

    private int readFreq(int cpu){
        String[] paths={"/sys/devices/system/cpu/cpu"+cpu+"/cpufreq/scaling_cur_freq",
                        "/sys/devices/system/cpu/cpu"+cpu+"/cpufreq/cpuinfo_cur_freq"};
        for(String p:paths) try(BufferedReader br=new BufferedReader(new FileReader(p))){
          return Integer.parseInt(br.readLine().trim())/1000;
        }catch(Exception ignored){}
        return -1;
    }

    private class CpuPanel extends View {
        Paint p=new Paint(3);
        CpuPanel(){super(MainActivity.this);}
        @Override protected void onDraw(Canvas c){
          super.onDraw(c); int count=Math.min(8,Runtime.getRuntime().availableProcessors());
          float gap=7, w=(getWidth()-gap*5)/4f, h=(getHeight()-gap*3)/2f;
          int max=0;
          for(int i=0;i<count;i++){
            int row=i/4,col=i%4; float x=col*(w+gap), y=row*(h+gap);
            int f=readFreq(i); if(f>max)max=f;
            p.setColor(panel); c.drawRect(x,y+17,x+w,y+h,p);
            p.setColor(Color.GRAY); p.setStrokeWidth(1);
            for(int k=1;k<5;k++){ c.drawLine(x,y+17+k*(h-17)/5,x+w,y+17+k*(h-17)/5,p); c.drawLine(x+k*w/5,y+17,x+k*w/5,y+h,p); }
            p.setColor(Color.rgb(40,150,45)); p.setStyle(Paint.Style.FILL);
            c.drawRect(x,y,x+w, y+17,p);
            p.setColor(Color.WHITE); p.setTextSize(12); c.drawText(f>0?String.format(Locale.US,"%.2fGHz",f/1000.0):"CPU "+i,x+3,y+13,p);
            if(f>0){ p.setColor(Color.rgb(30,130,35)); p.setStrokeWidth(4); c.drawLine(x+w*.58f,y+22,x+w,y+22,p); }
          }
          clockText.setText("MAX CPU CLOCK: "+(max>0?String.format(Locale.US,"%.2fGHz",max/1000.0):"N/A"));
        }
    }

    private class ChartView extends View {
        Paint p=new Paint(3); ArrayList<Double> values=new ArrayList<>(); boolean mini;
        ChartView(boolean m){super(MainActivity.this);mini=m;}
        synchronized void add(double v){values.add(v); postInvalidate();}
        synchronized void clear(){values.clear();invalidate();}
        @Override protected synchronized void onDraw(Canvas c){
          float w=getWidth(),h=getHeight(); p.setColor(panel); c.drawRect(0,0,w,h,p);
          p.setColor(Color.GRAY); p.setStrokeWidth(1);
          for(int i=0;i<=5;i++){float y=i*h/5;c.drawLine(0,y,w,y,p);}
          for(int i=0;i<=4;i++){float x=i*w/4;c.drawLine(x,0,x,h,p);}
          if(values.size()<1)return;
          double peak=0; for(double v:values)peak=Math.max(peak,v); if(peak<=0)peak=1;
          p.setColor(Color.rgb(25,240,0)); p.setStrokeWidth(2); p.setStyle(Paint.Style.FILL);
          float step=w/Math.max(60,values.size());
          for(int i=0;i<values.size();i++){
            float x=i*step; float y=(float)(h-(values.get(i)/peak)*h*.95);
            c.drawRect(x,y,x+Math.max(2,step*.8f),h,p);
          }
          p.setColor(Color.BLACK); p.setStrokeWidth(2); p.setStyle(Paint.Style.STROKE);
          for(int i=1;i<values.size();i++){
            float x1=(i-1)*step, x2=i*step;
            float y1=(float)(h-(values.get(i-1)/peak)*h*.95), y2=(float)(h-(values.get(i)/peak)*h*.95);
            c.drawLine(x1,y1,x2,y2,p);
          }
          p.setStyle(Paint.Style.FILL);
        }
    }
}
