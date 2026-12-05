# VAI — Verified Attendance Intelligence

نظام إدارة الحضور الجامعي الذكي (**VAI**) — يعمل محليًا على Windows (متصفح أو سطح مكتب `.exe`) ويعمل سحابيًا عبر رابط موحّد متعدد الأجهزة على **Vercel + Cloud PostgreSQL**.

برمجة : علي سامي مهنا الحسيني

---

## 1. التشغيل المحلي الفوري (Windows)

```powershell
.\.venv\Scripts\python.exe run_web.py
```

ثم افتح الرابط: `http://127.0.0.1:8080`

---

## 2. الرفع على Vercel (رابط سحابي يعمل من أي حاسوب أو هاتف)

1. ارفع مجلد المشروع إلى مستودع **GitHub** خاص بك.
2. افتح **Vercel** ← اضغط **Add New Project** واختر المستودع.
3. من تبويب **Storage** داخل مشروعك في Vercel، أضف قاعدة بيانات **Neon Postgres** (أو Supabase) واربطها بالمشروع — سيقوم Vercel بإضافة المتغير `DATABASE_URL` تلقائيًا.
4. من **Settings → Environment Variables** أضف:
   - `AUTH_SECRET` = نص سري عشوائي طويل (32 حرفًا أو أكثر).
5. اضغط **Deploy** (أو **Redeploy**).
6. افتح رابط موقعك `https://your-project.vercel.app`:
   - عند أول فتح فقط ستظهر شاشة **إنشاء المدير الأول (`Create Administrator`)** لإنشاء **الحساب الرئيسي**.
   - بعدها يدخل الجميع من شاشة **تسجيل الدخول (`VAI Login`)**، ويستطيع الحساب الرئيسي إنشاء حسابات الأساتذة والدكاترة والمشرفين والطلاب وتغيير رموزهم المرورية في أي وقت.

---

## 3. نسخة سطح المكتب المستقلة (`.exe`)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
.\.venv\Scripts\python.exe desktop.py
.\.venv\Scripts\pyinstaller.exe vai.spec
```
