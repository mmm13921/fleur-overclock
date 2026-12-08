# GlobalISel

## هدف
GlobalISel مسیر instruction selection در LLVM است. این مسیر IR را به نمایش‌های میانی مخصوص ماشین تبدیل می‌کند و در نهایت دستورهای هدف AArch64 را انتخاب می‌کند. GlobalISel جایگزین مسیر SelectionDAG در بخش instruction selection است؛ دو مسیر را نباید به‌عنوان دو pass مکملِ هم تصور کرد.

## وضعیت MEYS
- یک آزمایش مستقل روی شاخهٔ test/meys-v8.2-globalisel اجرا شده است.
- Run شمارهٔ 48133199367 با نتیجهٔ success تمام شده است.
- تست سخت‌گیرانهٔ AArch64 برای Cortex-A55 و Cortex-A76 با گزینه‌های -O0، -fglobal-isel و -global-isel-abort=1 موفق شده است.
- build کامل کرنل با -fglobal-isel نیز موفق شده و ThinLTO و Machine Outliner حفظ شده‌اند.
- این آزمایش بر مبنای V8.2 ساخته شده است؛ با build مبنای V8.3 یکی نیست و انتقال آن به مبنای V8.3 باید در یک build مستقل انجام شود.

## نکتهٔ مهم دربارهٔ fallback
تست سخت‌گیرانهٔ کوچک، fallback را ممنوع می‌کند و توانایی GlobalISel را برای probeهای مشخص بررسی می‌کند. build کامل کرنل اجازهٔ fallback برای عملیات پشتیبانی‌نشده را می‌دهد. بنابراین موفقیت build کامل به‌معنای تولید تمام کد کرنل فقط با GlobalISel نیست.

## محدودیت‌ها و وضعیت زمان اجرا
- audit قابلیت کامپایلر را بررسی می‌کند، نه سرعت یا پایداری runtime.
- هنوز ادعای افزایش عملکرد، کاهش latency یا بهبود مصرف انرژی ثبت نشده است.
- بوت و تست روی دستگاه باید جداگانه تأیید شود.

## مرجع build
- GitHub Actions: https://github.com/mmm13921/fleur-overclock/actions/runs/48133199367
- Branch: test/meys-v8.2-globalisel
- Commit: ef459d648194d2ea3cb68413742fa7fde9eeab1e
