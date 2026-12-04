# LinkedIn Post — RepairFlow

> Copy the block between the markers (the `<!-- ... -->` lines are only labels).
> The Arabic main post is the primary version; the long article is for LinkedIn Articles / carousel slides, and the English version is a mirror.
> Keep the main post under LinkedIn's 3,000-character limit.

---

## النسخة العربية (Main post)

<!-- AR_START -->
🚀 RepairFlow — إزاي رحلة "جهاز عميل" بتتحوّل من ورق وواتساب إلى 9 جداول SQL Server متكاملة؟

أي مركز صيانة بيقف عنده 4 أسئلة:
مين صاحب الجهاز؟ مين الورشة المسؤولة؟ القطعة اتخصمت من المخزون؟ العميل دفع كام والباقي عليه كام؟
المشروع ده بيجاوب على الأربعة من Record واحد… مش من 4 شاشات منفصلة.

🧩 الفكرة المعمارية
العميل مش Side Note، هو Root لشجرة بيانات كاملة:
CUSTOMER → DEVICE → REPAIRS → PAYMENT
وكل REPAIR مربوط بـ REPAIR_SHOP، والقطع بتيجي من MODULE_SUPPLIERS → MODULE → REPAIR_MODULE.

يعني "الإصلاح" هو نقطة التقاء 3 مسارات: العميل/الجهاز، الورشة، وقطع الغيار. أي Balance أو Pipeline أو Dashboard هو JOIN على المسارات دي.

🔄 الـ End-to-End Sequence (من الفورم للـ Dashboard)
1️⃣ CUSTOMER: UUID (NVARCHAR 36) + Phone UNIQUE — مفيش عميل مكرر.
2️⃣ DEVICE: FK → CUSTOMER بـ ON DELETE/UPDATE CASCADE.
3️⃣ REPAIRS: FK → DEVICE + FK → REPAIR_SHOP. هنا بيبدأ الإصلاح، مع CHECK: DATE_OUT >= DATE_IN و REPAIR_COST >= 0.
4️⃣ REPAIR_MODULE (Many-to-Many): لحظة الربط بتنفّذ جوه Transaction واحدة:
• INSERT في REPAIR_MODULE
• UPDATE MODULE SET QUANTITY = QUANTITY - ? WHERE MODULE_ID = ? AND QUANTITY >= ?
الشرط الأخير هو الـ Concurrency Guard: لو حد سبقك على آخر قطعة، الـ UPDATE بيرجّع 0 rows والـ Transaction بتتراجع بالكامل (require_affected). فك الربط بيرجّع الكمية +1.
5️⃣ PAYMENT: FK → REPAIRS + Type + Status + Date. الفورم بيحسب Live: Cost / Paid / Remaining، وبيحذّر قبل Overpayment.
6️⃣ Balance: مش Column متخزّن… ده Aggregate محسوب:
SUM(REPAIR_COST) - SUM(AMOUNT WHERE STATUS='Paid')
و HAVING > 0، وبيتقصّ عند 0 عشان مفيش رصيد سالب.
7️⃣ Dashboard: 4 KPI في Query واحد (Scalar Subqueries)، Pipeline بـ GROUP BY STATUS، Recent Repairs بـ 4-Table JOIN، و Customer Balances بـ LEFT JOIN على Subquery مجمّعة — كله Parameterized وعلى Connection واحد.
8️⃣ Delete: Cascade Preview بيعدّ الـ Dependent Rows الأول، وبعدها DELETE واحد وSQL Server بينضّف الشجرة كلها بالـ CASCADE.

⚙️ تحديات تقنية حقيقية
• Stock Integrity: Conditional UPDATE + Transaction + Rollback بدل "اقرأ الكمية ثم اطرح" (Race Condition).
• 7 CRUD Screens من غير 7 نسخ كود → Config-Driven Engine (Table / Fields / Validators / Junction).
• Dashboard من غير N+1 → fetch_many بيبعت الـ Queries على Connection واحد.
• Tkinter مفيهوش Gradients/Shadows → Canvas + Custom ttk Styles.
• SQL Server/pyodbc → اكتشاف ODBC Driver 18، Windows/SQL Auth، Encryption، وأخطاء مفهومة بدل Stack Trace.

🛠️ Stack: Python 3.14 · Tkinter/ttk · SQL Server/T-SQL · pyodbc · ODBC 18 · uuid · decimal · csv · ctypes · mss + imageio-ffmpeg (Demo فقط).

📊 Demo: 13 عميل · 18 جهاز · 4 ورش · 9 موديولات · 21 إصلاح · 25 دفعة · EGP 26,850.00 · 10 إصلاحات نشطة.

💬 سؤال للنقاش: إيه أصعب Integrity Issue قابلتك في نظام بيربط مخزون بمدفوعات؟

🔗 الكود:
https://github.com/abdelrahmanabuoelwafa-cell

#SQLServer #DatabaseDesign #Python #Tkinter #pyodbc #DataModeling #SoftwareEngineering #BuildInPublic
<!-- AR_END -->

---

## نسخة عربية أقصر (اختيارية)

<!-- AR_SHORT_START -->
🚀 RepairFlow — من ورق وواتساب إلى Workspace واحد لإدارة مركز صيانة كامل.

بنيت Desktop App بـ Python + Tkinter/ttk فوق SQL Server: Sidebar داكن + Dashboard حي + 7 وحدات CRUD.

🧩 فكرة النظام
العميل هو Root الشجرة: CUSTOMER → DEVICE → REPAIRS → PAYMENT، وكل إصلاح مربوط بـ REPAIR_SHOP وقطع الغيار عبر REPAIR_MODULE. أي رقم في الـ Dashboard هو JOIN على الشجرة دي.

🔄 الـ Sequence
1) CUSTOMER (UUID + Phone UNIQUE) → 2) DEVICE (FK + CASCADE) → 3) REPAIRS (Device + Shop + CHECK على التواريخ والتكلفة) → 4) ربط Module داخل Transaction بخصم مخزون مشروط → 5) PAYMENT (FK + تحذير Overpayment) → 6) Balance = إجمالي التكلفة − المدفوع → 7) Dashboard يعيد التجميع → 8) Delete بـ Cascade Preview.

✅ Highlights
• 4 KPI قابلة للضغط + Pipeline + Recent Repairs + Customer Balances.
• Live Search + Status Chips + Sorting + CSV Export.
• Forms بتحقق Inline + Cascade Preview.
• Stock-Aware Transactions + Order Shipment + Many-to-Many.
• EGP و dd/mm/yyyy + Friendly Errors + Retry.

🛠️ Stack: Python 3.14 · Tkinter/ttk · SQL Server · pyodbc · ODBC 18 · uuid · decimal · csv · mss + imageio-ffmpeg (Demo).

📊 Demo: 21 إصلاح · 25 دفعة · EGP 26,850.00 · 31/31 UI Checks.

🔗 https://github.com/abdelrahmanabuoelwafa-cell

#Python #Tkinter #SQLServer #pyodbc #DesktopApp #DatabaseDesign
<!-- AR_SHORT_END -->

---

## مقال طويل / Carousel (Long-form)

<!-- AR_LONG_START -->
العنوان: RepairFlow — تشريح نظام إدارة صيانة من الـ Customer Record للـ Dashboard

1) المشكلة
مركز الصيانة عادة بيعيش في 3 عوالم: دفتر ورق، ملف Excel، وشات واتساب. النتيجة: جهاز من غير صاحبه، قطعة اتصرفت من غير خصم مخزون، وعميل دفع ومفيش حد عارف الباقي عليه كام. repairflow بيحوّل الـ 3 عوالم دي لـ Single Source of Truth.

2) الـ Schema في 9 جداول
• CUSTOMER: CUSTOMER_ID (UUID / NVARCHAR 36)، Phone UNIQUE.
• DEVICE: FK → CUSTOMER، ON DELETE/UPDATE CASCADE.
• REPAIR_SHOP: بيانات الورشة، Staff Count بشرط >= 0، Name/Email UNIQUE.
• MODULE_SUPPLIERS: الموردين، Email/Phone UNIQUE.
• MODULE: قطعة الغيار + QUANTITY بشرط >= 0.
• REPAIRS: FK → DEVICE + FK → REPAIR_SHOP، مع CHECK على DATE_OUT >= DATE_IN و REPAIR_COST >= 0.
• PAYMENT: FK → REPAIRS، AMOUNT >= 0، Payment Type + Status + Date.
• REPAIR_MODULE و SUPPLIER_MODULE: Junction Tables بمفتاح مركّب (Composite PK).

3) ليه REPAIRS هو القلب؟
لأنه بيجمع 3 مسارات في Row واحد:
• العميل → DEVICE → REPAIRS
• الورشة → REPAIRS
• قطعة الغيار → REPAIR_MODULE → REPAIRS
من غير الجسر ده، أي تقرير هيحتاج يخمّن العلاقة. معاه، كل تقرير هو JOIN واضح.

4) رحلة الإصلاح خطوة بخطوة
• العميل بيتسجل مرة واحدة، والـ Phone UNIQUE بيمنع التكرار.
• الجهاز بيتسجل تحت العميل، والحذف بيمشي بالـ CASCADE.
• الإصلاح بيتفتح على Device + Shop + Status + Cost + Date.
• لو الإصلاح محتاج قطعة، الربط بيخصم من المخزون جوه نفس الـ Transaction.
• الدفعة بتتسجل على الإصلاح، والفورم بيوضّح Cost / Paid / Remaining لحظيًا.
• الـ Dashboard بيعيد تجميع كل ده في 4 KPI + Pipeline + Activity + Balances.

5) Integrity على مستوى الـ Stock
المشكلة الحقيقية مش "اطرح 1"، المشكلة لو اتنين بيبيعوا آخر قطعة في نفس اللحظة. الحل:
UPDATE MODULE SET QUANTITY = QUANTITY - ?
WHERE MODULE_ID = ? AND QUANTITY >= ?
الـ WHERE هو الـ Guard. لو رجّع 0 rows، الـ Transaction بتتراجع (require_affected) ومفيش Insert معلّق. فك الربط بيرجّع الكمية، والـ Shipment بيزوّدها ويربط المورد في Transaction واحدة.

6) الـ Balance مش Column
الرصيد محسوب من الـ Ledger:
SUM(REPAIR_COST) - SUM(AMOUNT WHERE STATUS = 'Paid')
ثم HAVING > 0، وبيتقصّ عند 0. ده يمنع أي تعارض بين رقم متخزّن ورقم فعلي، ويخلّي الـ Balance دائمًا مشتق من المصدر.

7) الـ Dashboard Query Design
• 4 KPI في Query واحد بـ Scalar Subqueries → Round Trip واحد بدل 4.
• Pipeline بـ GROUP BY STATUS.
• Recent Repairs بـ JOIN على 4 جداول.
• Customer Balances بـ LEFT JOIN على Subquery مجمّعة + HAVING.
• كل الاستعلامات Parameterized، والـ fetch_many بيشغّلها على Connection واحد.

8) الـ UI Architecture
• Config-Driven CRUD Engine: Table + Fields + Validators + Junction في Dict واحد، و7 شاشات من غير تكرار.
• Single-Window Shell: Sidebar داكن + Workspace + Status/Connection Badge.
• Dashboard: Gradient Hero على Canvas، KPI Cards قابلة للضغط، Deep Links بفلتر جاهز.
• Search / Sort / CSV في الذاكرة بعد تحميل الصفحة.
• Forms: Inline Validation، Today، Ctrl+Enter، Cascade Delete Preview.

9) أصعب 5 تحديات
• Race Condition على المخزون → Conditional UPDATE + Transaction + Rollback.
• تكرار شاشات CRUD → Config-Driven Engine.
• N+1 في الـ Dashboard → Query batches على Connection واحد.
• Tkinter بلا Gradients/Shadows → Canvas + Custom ttk Styles.
• اختلاف بيئات SQL Server → ODBC Driver Detection + Friendly Errors + Retry.

10) الـ Stack والنتيجة
Python 3.14 · Tkinter/ttk · SQL Server/T-SQL · pyodbc · ODBC Driver 18 · uuid · decimal · csv · ctypes · mss + imageio-ffmpeg للديمو.
النتيجة على Demo Data: 13 عميل، 18 جهاز، 4 ورش، 9 موديولات، 21 إصلاح، 25 دفعة، EGP 26,850.00، و31/31 UI Check.

الكود: https://github.com/abdelrahmanabuoelwafa-cell
<!-- AR_LONG_END -->

---

## English version (condensed)

<!-- EN_START -->
🚀 RepairFlow — how one customer device becomes a fully traceable SQL Server lifecycle.

Every repair center faces the same four questions:
Whose device is it? Which shop owns the job? Was the part deducted from stock? How much has the customer paid, and what is left?
This app answers all four from one record — not four disconnected screens.

🧩 The data model
CUSTOMER → DEVICE → REPAIRS → PAYMENT
Each REPAIR also points to REPAIR_SHOP, while parts flow through MODULE_SUPPLIERS → MODULE → REPAIR_MODULE.
A repair is the intersection of three paths: customer/device, shop, and spare parts. Every balance, pipeline, and dashboard metric is a JOIN over that tree.

🔄 End-to-end sequence
1️⃣ CUSTOMER: UUID (NVARCHAR 36) + UNIQUE phone.
2️⃣ DEVICE: FK → CUSTOMER with ON DELETE/UPDATE CASCADE.
3️⃣ REPAIRS: FK → DEVICE + FK → REPAIR_SHOP, with CHECKs on DATE_OUT >= DATE_IN and REPAIR_COST >= 0.
4️⃣ REPAIR_MODULE (many-to-many): linking runs in one transaction — INSERT the link, then:
UPDATE MODULE SET QUANTITY = QUANTITY - ? WHERE MODULE_ID = ? AND QUANTITY >= ?
That WHERE is the concurrency guard. If another user took the last unit, the UPDATE affects 0 rows and the whole transaction rolls back (require_affected). Unlinking restores +1.
5️⃣ PAYMENT: FK → REPAIRS + type + status + date. The form shows live Cost / Paid / Remaining and warns before overpayment.
6️⃣ Balance is not a stored column. It is an aggregate:
SUM(REPAIR_COST) - SUM(AMOUNT WHERE STATUS='Paid')
with HAVING > 0 and a floor at 0, so no negative balance can appear.
7️⃣ Dashboard: 4 KPIs in one query via scalar subqueries, pipeline via GROUP BY STATUS, recent repairs via a 4-table JOIN, balances via LEFT JOIN on an aggregated subquery — all parameterized on one connection.
8️⃣ Delete: cascade preview counts dependents first, then one DELETE lets SQL Server clean the tree through CASCADE.

⚙️ Real engineering challenges
• Stock integrity: conditional UPDATE + transaction + rollback instead of read-then-subtract (race condition).
• Seven CRUD screens without seven copies of code → config-driven engine.
• No N+1 dashboard → fetch_many batches queries on one connection.
• Tkinter has no gradients/shadows → Canvas + custom ttk styles.
• SQL Server/pyodbc → ODBC Driver 18 detection, Windows/SQL auth, encryption, friendly errors.

🛠️ Stack: Python 3.14 · Tkinter/ttk · SQL Server/T-SQL · pyodbc · ODBC 18 · uuid · decimal · csv · ctypes · mss + imageio-ffmpeg (demo only).

📊 Demo: 13 customers · 18 devices · 4 shops · 9 modules · 21 repairs · 25 payments · EGP 26,850.00 · 10 active repairs.

🔗 Code: https://github.com/abdelrahmanabuoelwafa-cell

#SQLServer #DatabaseDesign #Python #Tkinter #pyodbc #DataModeling #SoftwareEngineering #BuildInPublic
<!-- EN_END -->
