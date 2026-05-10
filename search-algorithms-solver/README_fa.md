<div dir="rtl">

<img src="logo.png" width="150" alt="Graph Search Logo" />

# 🌳 الگوریتم‌های جست‌وجو در گراف (با متاهیوریستیک‌ها)

[**English**](./README.md)

اجرای بصری الگوریتم‌های کلاسیک جست‌وجو روی گراف‌های دلخواه.  
شامل **روش‌های قطعی** (DFS, BFS, ID, UCS, A\*, SAP) و **متاهیوریستیک‌های
تصادفی** (Hill Climbing, Simulated Annealing, Beam Search, Genetic
Algorithm).  
کاملاً دو زبانه (انگلیسی و فارسی) – **بدون هیچ وابستگی خارجی**.

## 📥 دانلود نسخهٔ اجرایی (ویندوز)

فایل `.exe` آماده از آخرین نسخهٔ منتشرشده:  
[🔽 دانلود
Search Algorithms Solver.exe](https://github.com/alireza-ghavami/ai-course-projects/tree/main/search-algorithms-solver/releases/latest/download/Search%20Algorithms%20Solver.exe)

## ✨ امکانات

- ورود گراف‌های دلخواه (یال‌ها با وزن) و هیوریستیک‌های اختیاری
- ۱۰ الگوریتم: DFS, BFS, ID, UCS, A\*, SAP, Hill Climbing, Simulated
  Annealing, Beam Search, Genetic Algorithm
- نمایش گراف/درخت به‌صورت تعاملی با قابلیت اسکرول
- توضیح فرمول هر الگوریتم
- رابط کاربری تاریک، دو زبانه (انگلیسی / فارسی)

## 🚀 اجرا از روی کد منبع

1.  **دریافت مخزن**:

        git clone https://github.com/alireza-ghavami/ai-course-projects/tree/main/search-algorithms-solver.git
        cd search-algorithms-solver

2.  **اجرای اسکریپت** (نیاز به پایتون ۳.۷ یا بالاتر):

        python "Search Algorithms Solver.py"

هیچ بستهٔ اضافی نیاز نیست – همه چیز در کتابخانهٔ استاندارد پایتون موجود
است.

## 🔨 ساخت فایل اجرایی با PyInstaller

    pip install pyinstaller
    pyinstaller --onedir --windowed --noupx --icon="logo.png" --add-data "locale;locale" --add-data "logo.png;." "Search Algorithms Solver.py"

- در **لینوکس/macOS** جداکنندهٔ `--add-data` را `:` بگذارید.
- خروجی در پوشهٔ `dist/` قرار می‌گیرد.

## 🌐 تغییر زبان

با کلیک روی دکمهٔ `FA | EN` در نوار بالای برنامه، زبان را بین انگلیسی و
فارسی تغییر دهید.

## 📄 مجوز

پروژه تحت مجوز MIT منتشر شده است – برای جزئیات بیشتر به فایل `LICENSE`
یا پنجرهٔ **About** در برنامه مراجعه کنید.

------------------------------------------------------------------------

**ساخته شده با ❤️ توسط علیرضا قوامی**

</div>