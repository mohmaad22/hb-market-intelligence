# HB Market Intelligence — السيرفر الحقيقي

سيرفر Python (FastAPI) يجيب بيانات حقيقية من Finnhub (سعر، محللين، أخبار، أرباح،
ومؤشرات فنية إذا كانت متاحة بحسابك) ويعرضها بواجهة جاهزة — كل هذا خارج بيئة
المحادثة، فما فيه أي قيود شبكة.

## الملفات
- `main.py` — السيرفر (API + يقدّم الواجهة)
- `static/index.html` — الواجهة اللي تفتحها بالمتصفح
- `requirements.txt` — المكتبات المطلوبة

---

## طريقة النشر على Render (مجاني، بدون بطاقة ائتمان)

### الخطوة 1: انشئ حساب GitHub (إذا ما عندك)
روح إلى github.com وسجل حساب مجاني.

### الخطوة 2: ارفع هذي الملفات
1. سوّي repository جديد (اسمه مثلاً `hb-market-intelligence`)
2. ارفع فيه هذي الملفات الثلاث بنفس الهيكلة (main.py، requirements.txt، ومجلد static فيه index.html)

### الخطوة 3: أنشئ حساب Render
روح إلى render.com وسجل حساب مجاني (تقدر تسجل بحساب GitHub مباشرة).

### الخطوة 4: أنشئ خدمة جديدة
1. من لوحة Render اضغط **New +** ثم **Web Service**
2. اختر الـ repository اللي رفعته
3. عبّي الإعدادات:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. تحت **Environment Variables** أضف:
   - **Key:** `FINNHUB_API_KEY`
   - **Value:** مفتاحك من Finnhub (لا تكتبه بالكود، هنا بس آمن)
5. اضغط **Create Web Service**

### الخطوة 5: انتظر واستخدم
بعد ٢-٣ دقايق بيدي لك Render رابط مثل:
`https://hb-market-intelligence.onrender.com`

افتحه من أي جهاز — هذا موقعك الحقيقي، شغال ببيانات حية.

---

## ملاحظات صدق مهمة

- **خطة Finnhub المجانية** ما توفر بيانات الشموع التاريخية (candles) لمعظم الأسهم
  الأمريكية، فقسم "التحليل الفني" ممكن يطلع فاضي أو يقول "غير متاح" حتى لو
  رفعت السيرفر بنجاح. لتفعيله تحتاج ترقية اشتراك Finnhub.
- **Options / Dark Pool / Insider Trading** — Finnhub لا يوفرها إطلاقاً حتى
  بالخطط المدفوعة العادية؛ تحتاج مزود متخصص (مثل Unusual Whales أو CBOE
  DataShop)، وهذا خارج نطاق هذا الكود.
- **الخطة المجانية من Render** توقف السيرفر تلقائياً لو ما استُخدم لفترة، وأول
  طلب بعد التوقف ياخذ حوالي ٣٠ ثانية عشان يشتغل من جديد. هذا طبيعي.

## تجربته محلياً قبل الرفع (اختياري، لمن يعرف تيرمنال)
```
pip install -r requirements.txt
export FINNHUB_API_KEY=مفتاحك_هنا
uvicorn main:app --reload
```
ثم افتح: http://localhost:8000
