# mano-idea-discovery

> **اسکیل کشف شکاف بازار و ایده‌یابی برای بازار ایران** — از دل کامنت‌ها و نظرات واقعی کاربران و پروژه‌های سایت‌های کاریابی/فریلنسری.
>
> ساختهٔ **مهیار نوروزی (Mano)** · [github.com/mahyarnoorozi](https://github.com/mahyarnoorozi)

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Language: Persian](https://img.shields.io/badge/Language-Persian-blue.svg)
![Platform: OpenCode / Claude / ChatGPT / Cursor](https://img.shields.io/badge/Works%20with-OpenCode%20%7C%20Claude%20%7C%20ChatGPT%20%7C%20Cursor-purple.svg)

یک اسکیل **واحد و خودبسنده** برای AI: کاربر فقط همین اسکیل را نصب یا به AI می‌دهد؛ بدون پرامپت طولانی و بدون نیاز به چند اسکیل جدا. AI خودش بازار را می‌گردد، کامنت‌ها و پروژه‌های واقعی را می‌خواند، دردها را استخراج می‌کند و به ایدهٔ قابل‌اجرا با برنامهٔ اعتبارسنجی می‌رسد.

---

## این اسکیل چه کاری انجام می‌دهد؟

- **ایده‌یابی از صفر:** «ایده ندارم؛ چه اپ/سایت/افزونه‌ای بسازم؟» → از نیازسنجی تا ایدهٔ نهایی با امتیازدهی.
- **کشف شکاف بازار از کامنت‌های واقعی:** نظرات کاربران اپ‌ها و محصولات (کافه‌بازار، مایکت، دیجی‌کالا، خانومی، باسلام، راست‌چین، وردپرس.اورگ، دیوار، ترب و…).
- **تحلیل تقاضای پرداخت‌دار از سایت‌های کاریابی/فریلنسری:** پیدا کردن پروژه‌های تکراری در پونیشا، کارلنسر، جاب‌ینجا، جاب‌ویژن و ای‌استخدام → «چه محصولی بسازم که به همهٔ این کارفرماها فروخته شود؟»
- **تقویت کسب‌وکار فعلی:** «چه فیچر یا خدمت جدیدی به کسب‌وکارم اضافه کنم که نیاز روز جامعه باشد؟» با ۷ معیار وزن‌دار (تقاضا، درد، درآمد، امکان‌پذیری، خلأ رقابتی، توزیع، هم‌افزایی).
- **برآورد درآمد شفاف:** سه سناریوی محافظه‌کارانه/پایه/خوش‌بینانه + برنامهٔ اعتبارسنجی ۷ روزه.
- **سایت یا دادهٔ دلخواه کاربر:** اگر کاربر بگوید «فلان سایت را چک کن» یا «این کامنت‌ها/CSV/اسکرین‌شات را تحلیل کن»، همان منبع اصلی می‌شود؛ اسکیل محدود به فهرست سایت‌ها نیست.

---

## نصب — سه راه راحت (هرکدام را دوست داشتی)

| وضعیت تو | راحت‌ترین راه |
|---|---|
| AI چت وب (ChatGPT، Claude.ai، Gemini و…) یا فقط می‌خواهی فایل را بدهی | **راه ۱:** فایل `SKILL.md` یا لینک Raw/ریپو را به AI بده |
| OpenCode یا Claude Code روی سیستم داری | **راه ۲:** نصب یک‌خطی با `curl` |
| AI ترمینال‌دار داری (OpenCode، Claude Code، Codex، Cursor Agent و…) | **راه ۳:** لینک ریپو را بده و بگو «ستاپ کن» |

### راه ۱) بدون نصب: فقط فایل اسکیل یا لینک را بده

**الف) فایل اسکیل را بده:** فایل [`SKILL.md`](SKILL.md) را باز کن و متنش را به AI بچسبان (اگر AI بخش frontmatter را نمی‌فهمد، خطوط بین دو `---` اول فایل را حذف کن)، یا خود فایل را ضمیمه/آپلود کن.

**ب) لینک Raw اسکیل را بده:**

```text
https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/SKILL.md
```

**ج) لینک ریپو را بده** (اگر AI مرورگر/دسترسی وب دارد، خودش `README.md` و `SKILL.md` و در صورت نیاز `references/` را می‌خواند):

```text
https://github.com/mahyarnoorozi/mano-idea-discovery
```

> نکته: `SKILL.md` خودش مسیر کار را کامل جلو می‌برد. جزئیات بیشترِ منابع، APIها و قالب‌ها در پوشهٔ `references/` است؛ اگر AI وب فقط به یک لینک دسترسی دارد، لینک ریپو یا هر سه فایل `references/` را هم بده تا کامل‌ترین نتیجه را بگیری.

### راه ۲) نصب یک‌خطی (OpenCode / Claude Code روی macOS و Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/install.sh | sh
```

این دستور خودش OpenCode و/یا Claude Code را روی سیستم تشخیص می‌دهد و اسکیل را در مسیر درست نصب می‌کند. برای انتخاب دستی:

```bash
# فقط OpenCode → ~/.config/opencode/skills/mano-idea-discovery
curl -fsSL https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/install.sh | sh -s -- --opencode

# فقط Claude Code → ~/.claude/skills/mano-idea-discovery
curl -fsSL https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/install.sh | sh -s -- --claude

# هر دو
curl -fsSL https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/install.sh | sh -s -- --all

# مسیر دلخواه (نام پوشهٔ mano-idea-discovery خودکار ساخته می‌شود)
curl -fsSL https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/install.sh | sh -s -- --dir ~/my-skills
```

بعد ابزارت را ری‌استارت کن؛ اسکیل با نام `mano-idea-discovery` در فهرست اسکیل‌ها ظاهر می‌شود. (اسکریپت به `git` یا `curl` نیاز دارد و اگر `git` نبود، از tarball گیت‌هاب استفاده می‌کند.)

### راه ۳) لینک ریپو + «ستاپ کن» به AI ترمینال‌دار

اگر AI تو به ترمینال/فایل دسترسی دارد (OpenCode، Claude Code، Codex، Cursor Agent و…)، فقط همین پیام را بده:

```text
این ریپو را نصب کن و به‌عنوان اسکیل فعال کن:
https://github.com/mahyarnoorozi/mano-idea-discovery

پوشه را در مسیر اسکیل‌های همین ابزار بگذار
(OpenCode: ~/.config/opencode/skills/mano-idea-discovery
 · Claude Code: ~/.claude/skills/mano-idea-discovery)
و بعد چک کن اسکیل با نام mano-idea-discovery شناسایی می‌شود.
```

### راه ۴) نصب دستی یا دانلود ZIP (اختیاری)

OpenCode:

```bash
git clone https://github.com/mahyarnoorozi/mano-idea-discovery.git ~/.config/opencode/skills/mano-idea-discovery
```

Claude Code:

```bash
git clone https://github.com/mahyarnoorozi/mano-idea-discovery.git ~/.claude/skills/mano-idea-discovery
```

یا از دکمهٔ **Code → Download ZIP** (یا تب **Releases**) دانلود کن، از حالت زیپ دربیاور و پوشه را با نام `mano-idea-discovery` در مسیر اسکیل‌های ابزارت بگذار.

---

## طرز استفاده

بعد از نصب، کافی است در چت به AI بگویی چه می‌خواهی. مثال‌ها:

```text
ایده ندارم؛ می‌خوام یه اپ اندروید ایرانی بسازم. بازار رو بگرد ببین کدوم حوزه شکاف داره.
```

```text
یه اپ مدیریت مالی ساختم؛ برو نظرات کاربران اپ‌های مشابه رو بخون و بگو چه فیچری اضافه کنم.
```

```text
پروژه‌های سایت‌های کاریابی رو چک کن ببین چه نیازی پرتکرار شده که بشه براش محصول ساخت.
```

```text
فلان سایت را چک کن و کامنت‌های کاربرانش را تحلیل کن.
```

```text
این فایل CSV / این اسکرین‌شات کامنت‌ها را تحلیل کن و شکاف‌های بازار را دربیار.
```

`mano-idea-discovery` خودش مسیر کار را جلو می‌برد:

1. **مرحلهٔ ۰ — نیازسنجی:** حداکثر ۷ سؤال کوتاه گزینه‌دار (نوع محصول، حوزه، بازار، مدل درآمد، منابع، دسترسی داده، سایت/دادهٔ خاص).
2. **مرحلهٔ ۱ — طرح تحقیق:** دستهٔ هدف، رقبا، منابع داده، حجم نمونه و روش دسترسی — و تأیید کاربر.
3. **مرحلهٔ ۲ — جمع‌آوری شواهد:** خواندن نظرات و پروژه‌های واقعی با روش‌های تأییدشده (Markdown → دادهٔ داخل HTML → API سایت → مرورگر → دادهٔ کاربر) و ثبت با لینک و تاریخ.
4. **مرحلهٔ ۳ — تحلیل شکاف و دردها:** دسته‌بندی دردها، فراوانی، شدت، آمادگی پرداخت، تحلیل پروژه‌های تکراری.
5. **مرحلهٔ ۴ — ایده‌پردازی و امتیازدهی:** ۳ تا ۵ ایده با امتیاز وزنی، برآورد درآمد شفاف (با برچسب «فرض»).
6. **مرحلهٔ ۵ — گزارش نهایی:** ایدهٔ برنده، MVP، قیمت‌گذاری فرضی، کانال‌های جذب و برنامهٔ اعتبارسنجی ۷ روزه.

---

## روش خواندن متن و نظرات سایت‌ها

اسکیل «تبدیل کل صفحه به Markdown» را تنها راه نمی‌داند؛ چون کامنت‌های پشت دکمهٔ «نظرهای بیشتر» در HTML اولیه نیستند. ترتیب کار:

1. **مارک‌داون/متن صفحه** برای متن‌های ثابت (عنوان، مشخصات، قیمت، امتیاز کلی).
2. **دادهٔ تودرتو در HTML** مثل `__NEXT_DATA__` یا `application/ld+json` (نمونه: باسلام).
3. **API خود سایت** که با مرورگر/Network کشف و مستقیم صدا زده می‌شود (سریع‌ترین و کامل‌ترین راه).
4. **مرورگر** با کلیک/اسکرول روی «همه نظرها / نظرهای بیشتر / مشاهده بیشتر».
5. اگر هیچ‌کدام نبود، **درخواست داده از کاربر** (اسکرین‌شات/متن/CSV).

### نمونه‌های تأییدشده (تست‌شده در ۱۸ دسامبر ۲۰۲۶)

| سایت | روش خواندن نظرات بدون مرورگر |
|---|---|
| کافه‌بازار | `POST https://api.cafebazaar.ir/rest-v1/process/ReviewRequest` — ۲۰ نظر در هر بازه |
| دیجی‌کالا | `GET https://api.digikala.com/v1/rate-review/products/<id>/?page=N` + هدرهای `x-web-client` و کوکی |
| خانومی | `GET https://www.khanoumi.com/api/cml/v1/products/id/<id>/comments?page_number=N&page_size=30` |
| باسلام | نظرات داخل `__NEXT_DATA__` صفحهٔ محصول؛ جست‌وجو با `services.basalam.com/web/v1/search/product/search` |
| مایکت | صفحهٔ اپ با JSON-LD (امتیاز، تعداد نظرات، ۳ نظر)؛ جست‌وجو با مرورگر |
| وردپرس.اورگ | API عمومی `plugins/info/1.2` + فید ریویوها |
| پونیشا / کارلنسر | جست‌وجوی پروژه‌ها با `query=` / `q=` |
| جاب‌ینجا / جاب‌ویژن / ای‌استخدام | جاب‌ینجا با مرورگر؛ جاب‌ویژن و ای‌استخدام قابل واکشی |

جزئیات کامل هر کدام (هدرها، بدنهٔ درخواست، مسیر فیلدها) در `references/iranian-sources.md` آمده است.

---

## پیش‌نیازها و نکات مهم

- **به AI خود دسترسی وب/مرورگر بده** تا خودش کامنت‌ها و پروژه‌ها را جمع کند (مثل ChatGPT با Browsing، Claude با مرورگر، یا OpenCode با ابزار مرورگر). اسکیل صریحاً به AI یادآوری می‌کند که **اول از وب‌سرچ، مرورگر و هر مهارت جست‌وجو/مرورگر خودش فعالانه استفاده کند** و تا وقتی چنین ابزاری دارد از کاربر داده نخواهد؛ نام ابزار هم مهم نیست، هر AI ممکن است اسم متفاوتی داشته باشد.
- اگر AI مرورگر ندارد، اشکالی ندارد: طبق اسکیل، اسکرین‌شات/متن/CSV از تو می‌خواهد و تحلیل را کامل انجام می‌دهد.
- **هیچ داده‌ای ساخته نمی‌شود:** هر آمار و نقل‌قول باید منبع واقعی + لینک + تاریخ داشته باشد.
- اعداد درآمدی همیشه با برچسب **«فرض»** و نیازمند **اعتبارسنجی ۷ روزه** هستند؛ وعدهٔ درآمد قطعی داده نمی‌شود.
- فقط دادهٔ عمومی خوانده می‌شود؛ بدون دور زدن لاگین/کپچا و با نرخ درخواست کم.
- برخی سایت‌ها ممکن است از شبکهٔ تو در دسترس نباشند یا ساختارشان عوض شود؛ اسکیل در آن صورت صریح اعلام می‌کند و سراغ دادهٔ تو یا منابع جایگزین می‌رود.

---

## ساختار ریپو

```text
mano-idea-discovery/
├── SKILL.md                        # پرامپت کامل اسکیل (مراحل ۰ تا ۵ + قوانین + حالت تقویت کسب‌وکار)
├── README.md                       # همین راهنما
├── install.sh                      # نصب‌کنندهٔ یک‌خطی برای OpenCode / Claude Code / مسیر دلخواه
├── LICENSE                         # مجوز MIT
└── references/
    ├── iranian-sources.md          # منابع دادهٔ ایرانی + APIها و روش‌های تأییدشده + سیگنال پروژه‌های تکراری
    ├── templates.md                # قالب جدول‌ها، امتیازدهی، فرمول درآمد و گزارش
    └── tools-and-skills.md         # روش عمومی خواندن صفحه/نظرات هر سایت + ابزارها و رفتار جایگزین
```

---

## مشارکت و گزارش مشکل

- باگ یا پیشنهاد بهبود؟ یک **Issue** در همین ریپو باز کن.
- برای اضافه کردن سایت/API جدید یا اصلاح روش دسترسی، **Pull Request** بفرست؛ لطفاً لینک منبع و تاریخ تست را هم بنویس.
- اگر سایت جدیدی کشف کردی که بدون مرورگر قابل خواندن است، خوشحال می‌شوم در `references/iranian-sources.md` اضافه‌اش کنی.

---

## مجوز

[MIT](LICENSE) © 2026 مهیار نوروزی (Mano)

---

<details>
<summary>English summary</summary>

**mano-idea-discovery** is a self-contained AI agent skill for Iranian market-gap discovery and product idea generation. It reads real user reviews and freelance/job project demand, extracts pain points, scores ideas with weighted criteria, and produces a final report with an MVP plan and a 7-day validation roadmap. It works with OpenCode, Claude Code, ChatGPT, Claude.ai, Cursor, or any AI that can accept a system prompt. Site-specific verified access recipes cover Cafe Bazaar, Digikala, Khanoumi, Basalam, Myket, WordPress.org, Ponisha, Karlancer, Jobinja, Jobvision, and E-estekhdam — and the general reading playbook works for any site or dataset the user specifies.

</details>
