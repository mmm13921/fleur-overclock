package dev.meysam.cputhrottlingasm;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.SystemClock;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Color;
import android.graphics.Typeface;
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

    private final int bg=Color.rgb(13,17,25), card=Color.rgb(25,32,44), card2=Color.rgb(31,40,54);
    private final int white=Color.rgb(239,243,250), muted=Color.rgb(151,164,183), accent=Color.rgb(70,210,155);
    private TextView timer, liveGips, maxText, avgText, minText, clockText, status, threadInfo;
    private Button startButton, optionsButton, cButton;
    private ChartView performanceChart;
    private CpuPanel cpuPanel;
    private int threadCount=1, durationSeconds=300;
    private volatile boolean running=false, stopRequested=false;
    private long startedAt=0;
    private double maxGips=0, minGips=Double.MAX_VALUE, sumGips=0;
    private int samples=0;

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(bg);
        getWindow().setNavigationBarColor(bg);
        getWindow().getDecorView().setSystemUiVisibility(0);

        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16),dp(14),dp(16),dp(22));
        root.setBackgroundColor(bg);

        TextView heading=text("CPU THROTTLING",20,white,true);
        root.addView(heading);
        TextView sub=text("ARM64 ASSEMBLY BENCHMARK",11,muted,true);
        LinearLayout.LayoutParams subLp=new LinearLayout.LayoutParams(-1,-2); subLp.topMargin=dp(3); root.addView(sub,subLp);

        LinearLayout top=cardRow();
        timer=text("00:00",16,muted,true);
        timer.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
        top.addView(timer,new LinearLayout.LayoutParams(0,dp(54),1));
        root.addView(top,lpTop(14));

        LinearLayout live=cardColumn();
        TextView liveLabel=text("LIVE PERFORMANCE",12,muted,true);
        liveLabel.setGravity(Gravity.CENTER);
        live.addView(liveLabel);
        liveGips=text("--.---",42,accent,true);
        liveGips.setGravity(Gravity.CENTER);
        live.addView(liveGips);
        TextView unit=text("GIPS  •  BILLION INSTRUCTIONS / SECOND",10,muted,true);
        unit.setGravity(Gravity.CENTER);
        live.addView(unit);
        root.addView(live,lpTop(12));

        LinearLayout stats=cardRow();
        maxText=stat(stats,"MAX","--");
        avgText=stat(stats,"AVERAGE","--");
        minText=stat(stats,"MIN","--");
        root.addView(stats,lpTop(10));

        LinearLayout chartCard=cardColumn();
        chartCard.addView(text("PERFORMANCE HISTORY",13,white,true));
        performanceChart=new ChartView();
        chartCard.addView(performanceChart,new LinearLayout.LayoutParams(-1,dp(165)));
        root.addView(chartCard,lpTop(10));

        LinearLayout cpuCard=cardColumn();
        cpuCard.addView(text("CPU FREQUENCY",13,white,true));
        cpuPanel=new CpuPanel();
        cpuCard.addView(cpuPanel,new LinearLayout.LayoutParams(-1,dp(116)));
        clockText=text("MAX CLOCK  --",12,accent,true);
        cpuCard.addView(clockText);
        root.addView(cpuCard,lpTop(10));

        threadInfo=text("THREADS  1  •  DURATION  5 MIN",12,muted,true);
        threadInfo.setGravity(Gravity.CENTER);
        root.addView(threadInfo,lpTop(12));

        startButton=button("START TEST",accent,bg);
        root.addView(startButton,lpTop(8),new LinearLayout.LayoutParams(-1,dp(58)));

        LinearLayout actions=cardRow();
        optionsButton=button("SETTINGS",card2,white);
        cButton=button("C TEST",card2,white);
        actions.addView(optionsButton,new LinearLayout.LayoutParams(0,dp(52),1));
        LinearLayout.LayoutParams cLp=new LinearLayout.LayoutParams(0,dp(52),1); cLp.leftMargin=dp(8);
        actions.addView(cButton,cLp);
        root.addView(actions,lpTop(8));

        status=text("READY  •  PRESS START TO BEGIN",11,muted,true);
        status.setGravity(Gravity.CENTER);
        root.addView(status,lpTop(12));

        ScrollView scroll=new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(bg);
        scroll.addView(root);
        setContentView(scroll);

        startButton.setOnClickListener(v->{ if(running) stopRequested=true; else startTest(); });
        optionsButton.setOnClickListener(v->showOptions());
        cButton.setOnClickListener(v->runCtest());
    }

    private int dp(float v){return (int)(v*getResources().getDisplayMetrics().density+0.5f);}
    private LinearLayout.LayoutParams lpTop(int margin){LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.topMargin=dp(margin);return p;}
    private TextView text(String s,int size,int color,boolean bold){
        TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);
        if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return t;
    }
    private LinearLayout cardColumn(){
        LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);l.setPadding(dp(14),dp(12),dp(14),dp(12));l.setBackground(round(card,14));return l;
    }
    private LinearLayout cardRow(){
        LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.HORIZONTAL);l.setGravity(Gravity.CENTER_VERTICAL);l.setPadding(dp(12),dp(8),dp(12),dp(8));l.setBackground(round(card,14));return l;
    }
    private android.graphics.drawable.GradientDrawable round(int color,int radius){
        android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));return d;
    }
    private Button button(String s,int color,int fg){
        Button b=new Button(this);b.setText(s);b.setTextSize(15);b.setTextColor(fg);b.setTypeface(Typeface.DEFAULT,Typeface.BOLD);
        b.setAllCaps(false);b.setMinHeight(dp(52));b.setPadding(dp(12),dp(8),dp(12),dp(8));b.setBackground(round(color,12));return b;
    }
    private TextView stat(LinearLayout row,String title,String value){
        LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setGravity(Gravity.CENTER);box.setPadding(dp(3),dp(8),dp(3),dp(8));
        TextView a=text(title,10,muted,true),b=text(value+" GIPS",14,white,true);a.setGravity(Gravity.CENTER);b.setGravity(Gravity.CENTER);
        box.addView(a);box.addView(b);row.addView(box,new LinearLayout.LayoutParams(0,-2,1));return b;
    }
    private void showOptions(){
        LinearLayout box=new LinearLayout(this);box.setPadding(dp(20),dp(8),dp(20),0);box.setOrientation(LinearLayout.VERTICAL);
        EditText threads=new EditText(this);threads.setInputType(InputType.TYPE_CLASS_NUMBER);threads.setSingleLine(true);threads.setText(""+threadCount);
        EditText minutes=new EditText(this);minutes.setInputType(InputType.TYPE_CLASS_NUMBER);minutes.setSingleLine(true);minutes.setText(""+(durationSeconds/60));
        box.addView(text("Requested threads (1–10000)",14,white,true));box.addView(threads);
        box.addView(text("Duration in minutes (5–60)",14,white,true));box.addView(minutes);
        new AlertDialog.Builder(this).setTitle("BENCHMARK SETTINGS").setView(box)
          .setNegativeButton("CANCEL",null).setPositiveButton("SAVE",(d,w)->{
            try{int n=Integer.parseInt(threads.getText().toString());int m=Integer.parseInt(minutes.getText().toString());
              if(n<1||n>10000||m<5||m>60)throw new Exception();
              threadCount=n;durationSeconds=m*60;threadInfo.setText("THREADS  "+n+"  •  DURATION  "+m+" MIN");
            }catch(Exception e){Toast.makeText(this,"Threads 1–10000; duration 5–60 min",Toast.LENGTH_LONG).show();}
          }).show();
    }
    private void startTest(){
        running=true;stopRequested=false;startedAt=SystemClock.elapsedRealtime();
        maxGips=0;minGips=Double.MAX_VALUE;sumGips=0;samples=0;performanceChart.clear();
        liveGips.setText("--.---");startButton.setText("STOP TEST");cButton.setEnabled(false);optionsButton.setEnabled(false);
        status.setText("TEST RUNNING  •  LIVE GIPS UPDATES EVERY SECOND");
        new Thread(()->{
          int elapsed=0;
          while(elapsed<durationSeconds&&!stopRequested){
            long[] r=runAssembly(threadCount,1000);
            if(r==null||r.length<3||r[1]<=0)break;
            double seconds=r[1]/1e9;
            // GIPS is estimated using the seven instructions in each measured assembly loop iteration.
            double gips=(r[0]*7.0/seconds)/1e9;
            elapsed=(int)((SystemClock.elapsedRealtime()-startedAt)/1000);
            maxGips=Math.max(maxGips,gips);minGips=Math.min(minGips,gips);sumGips+=gips;samples++;
            performanceChart.add(gips);
            final String tm=String.format(Locale.US,"%02d:%02d",elapsed/60,elapsed%60);
            final String val=String.format(Locale.US,"%.3f",gips);
            final String maxS=String.format(Locale.US,"%.3f GIPS",maxGips);
            final String avgS=String.format(Locale.US,"%.3f GIPS",sumGips/samples);
            final String minS=String.format(Locale.US,"%.3f GIPS",minGips);
            runOnUiThread(()->{
              timer.setText(tm);liveGips.setText(val);maxText.setText(maxS);avgText.setText(avgS);minText.setText(minS);cpuPanel.invalidate();
            });
          }
          runOnUiThread(()->{
            running=false;startButton.setText("START TEST");cButton.setEnabled(true);optionsButton.setEnabled(true);
            status.setText(stopRequested?"TEST STOPPED":"TEST FINISHED");
          });
        }).start();
    }
    private void runCtest(){
        cButton.setEnabled(false);status.setText("NATIVE C TEST RUNNING");
        new Thread(()->{long n=runNativeC(10000);runOnUiThread(()->{
          status.setText(String.format(Locale.US,"NATIVE C  •  %,d ITERATIONS / 10 SEC",n));cButton.setEnabled(true);
        });}).start();
    }
    private int readFreq(int cpu){
        String[] paths={"/sys/devices/system/cpu/cpu"+cpu+"/cpufreq/scaling_cur_freq","/sys/devices/system/cpu/cpu"+cpu+"/cpufreq/cpuinfo_cur_freq"};
        for(String p:paths)try(BufferedReader br=new BufferedReader(new FileReader(p))){return Integer.parseInt(br.readLine().trim())/1000;}catch(Exception ignored){}
        return -1;
    }
    private class CpuPanel extends View{
        Paint p=new Paint(3);CpuPanel(){super(MainActivity.this);setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
        @Override protected void onDraw(Canvas c){
          super.onDraw(c);int count=Math.min(8,Runtime.getRuntime().availableProcessors());
          float gap=dp(7),w=(getWidth()-gap*3)/4f,h=(getHeight()-gap)/2f;int max=0;
          for(int i=0;i<count;i++){
            int row=i/4,col=i%4;float x=col*(w+gap),y=row*(h+gap);int f=readFreq(i);if(f>max)max=f;
            p.setColor(card2);c.drawRoundRect(x,y,x+w,y+h,dp(7),dp(7),p);
            p.setColor(muted);p.setTextSize(dp(10));p.setTypeface(Typeface.DEFAULT_BOLD);c.drawText("CPU "+i,x+dp(7),y+dp(16),p);
            p.setColor(accent);p.setTextSize(dp(12));c.drawText(f>0?String.format(Locale.US,"%.2f GHz",f/1000000.0):"N/A",x+dp(7),y+dp(34),p);
            p.setColor(Color.rgb(55,70,88));c.drawRoundRect(x+dp(7),y+h-dp(10),x+w-dp(7),y+h-dp(5),dp(3),dp(3),p);
            if(f>0){float ratio=Math.min(1f,f/2500000f);p.setColor(accent);c.drawRoundRect(x+dp(7),y+h-dp(10),x+dp(7)+(w-dp(14))*ratio,y+h-dp(5),dp(3),dp(3),p);}
          }
          clockText.setText("MAX CLOCK  "+(max>0?String.format(Locale.US,"%.2f GHz",max/1000000.0):"N/A"));
        }
    }
    private class ChartView extends View{
        Paint p=new Paint(3);ArrayList<Double> values=new ArrayList<>();
        ChartView(){super(MainActivity.this);}
        synchronized void add(double v){values.add(v);if(values.size()>90)values.remove(0);postInvalidate();}
        synchronized void clear(){values.clear();invalidate();}
        @Override protected synchronized void onDraw(Canvas c){
          float w=getWidth(),h=getHeight();p.setColor(card2);c.drawRoundRect(0,0,w,h,dp(8),dp(8),p);
          p.setColor(Color.rgb(48,61,78));p.setStrokeWidth(1);
          for(int i=1;i<4;i++){float y=i*h/4;c.drawLine(dp(4),y,w-dp(4),y,p);}
          if(values.isEmpty())return;
          double peak=0;for(double v:values)peak=Math.max(peak,v);if(peak<=0)peak=1;
          p.setColor(accent);p.setStrokeWidth(dp(2));p.setStyle(Paint.Style.STROKE);p.setStrokeJoin(Paint.Join.ROUND);
          float step=(w-dp(16))/Math.max(89,values.size()-1);
          for(int i=1;i<values.size();i++){
            float x1=dp(8)+(i-1)*step,x2=dp(8)+i*step;
            float y1=(float)(h-dp(8)-(values.get(i-1)/peak)*(h-dp(18)));
            float y2=(float)(h-dp(8)-(values.get(i)/peak)*(h-dp(18)));
            c.drawLine(x1,y1,x2,y2,p);
          }
          p.setStyle(Paint.Style.FILL);
        }
    }
}