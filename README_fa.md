<div dir="rtl">

# 🧠 مجموعه ابزارهای هوش مصنوعی و الگوریتم‌ها

[**English**](./README.md)

> **🚧 در حال توسعه** – این مخزن به‌طور فعال در حال گسترش است. پروژه‌ها و
> مستندات بیشتری به‌زودی اضافه خواهد شد.

مجموعه‌ای از چهار برنامهٔ تعاملی مبتنی بر Python/Tkinter که شامل جست‌وجو در
گراف، مکانیابی ربات، مسئلهٔ N‑Queen و پازل ۸ می‌شود.  
تمام برنامه‌ها دو زبانه (انگلیسی و فارسی) هستند و **تنها از کتابخانه‌های
استاندارد پایتون** استفاده می‌کنند – بدون هیچ وابستگی خارجی.

## 📦 برنامه‌ها

| \#  | برنامه                         | توضیح                                                                                                 |
|-----|--------------------------------|-------------------------------------------------------------------------------------------------------|
| ۱   | **الگوریتم‌های جست‌وجو در گراف** | نمایش پیمایش درخت/گراف با DFS, BFS, ID, UCS, A\* و روش‌های تصادفی (Hill Climbing, SA, Beam, GA).       |
| ۲   | **مکانیابی ربات + مسیریابی**   | شبیه‌سازی رباتی که با چرخهٔ predict‑update مکان خود را پیدا می‌کند و با الگوریتم‌های مسیریابی حرکت می‌کند. |
| ۳   | **حل‌کنندهٔ N‑Queen**            | حل مسئلهٔ N‑Queen با الگوریتم‌های قطعی و تصادفی؛ نمایش تمام جواب‌ها یا جواب‌های یکتا، پشتیبانی از N≥۴.    |
| ۴   | **پازل ۸**                     | پازل ۸ تعاملی با حل‌کنندهٔ خودکار A\* و امکان وارد کردن صفحهٔ دلخواه.                                    |

## 🔗 لینک دریافت هر برنامه

| برنامه         | لینک گیت‌هاب                                                                |
|----------------|----------------------------------------------------------------------------|
| جست‌وجو در گراف | [graph-search](https://github.com/alireza-ghavami/ai-course-projects/tree/main/search-algorithms-solver)             |
| مکانیابی ربات  | [robot-localization](https://github.com/alireza-ghavami/ai-course-projects/tree/main/robot-localization-simulator)   |
| N-Queens       | [nqueens](https://github.com/alireza-ghavami/ai-course-projects/tree/main/n-queens-visualizer)                       |
| پازل ۸         | [8puzzle](https://github.com/alireza-ghavami/ai-course-projects/tree/main/eight-puzzle-solver)                       |

## 🚀 نحوهٔ اجرا

1.  **دریافت مخزن** (یا دانلود فایل ZIP):

        git clone https://github.com/alireza-ghavami/ai-course-projects.git
        cd ai-course-projects

2.  **ورود به پوشهٔ برنامهٔ مورد نظر**:

        cd search-algorithms-solver     # or robot-localization-simulator / n-queens-visualizer / eight-puzzle-solver

3.  **اجرا با پایتون** (نیاز به نسخهٔ ۳.۷ یا بالاتر):

        python "Search Algorithms Solver.py"

    هیچ بستهٔ اضافی نیاز نیست – همه چیز در کتابخانهٔ استاندارد موجود است.

## 🔨 ساخت فایل اجرایی مستقل (PyInstaller)

می‌توانید با PyInstaller یک فایل اجرایی واحد بسازید:

    pip install pyinstaller
    pyinstaller --onedir --windowed --noupx --icon="logo.png" --add-data "locale;locale" --add-data "logo.png;." "Search Algorithms Solver.py"

- در **لینوکس/macOS** جداکنندهٔ `--add-data` را `:` قرار دهید.
- اگر فایل `.spec` وجود دارد، از `pyinstaller app.spec` استفاده کنید.
- خروجی در پوشهٔ `dist/` قرار می‌گیرد.

## 🌐 تغییر زبان

با کلیک روی دکمهٔ `FA | EN` در نوار بالای برنامه، زبان بین انگلیسی و
فارسی تغییر می‌کند.  
فایل‌های ترجمه (`.po`/`.mo`) در پوشهٔ `locale/` قرار دارند. برای کامپایل
فایل‌های `.po` به‌روز شده، از دستور زیر استفاده کنید:

    msgfmt locale/fa/LC_MESSAGES/NameOfTheApp.po -o locale/fa/LC_MESSAGES/NameOfTheApp.mo

## 📄 مجوز

پروژه تحت مجوز MIT منتشر شده است – برای جزئیات بیشتر به فایل `LICENSE`
یا پنجرهٔ **About** در هر برنامه مراجعه کنید.

------------------------------------------------------------------------

**ساخته شده با ❤️ توسط علیرضا قوامی**

</div>