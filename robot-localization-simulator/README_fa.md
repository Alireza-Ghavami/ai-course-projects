<div dir="rtl">

<img src="logo.png" width="150" alt="Robot Localization Logo" />

# 🤖 مکانیابی ربات + الگوریتم‌های مسیریابی

[**English**](./README.md)

شبیه‌سازی رباتی که با چرخهٔ **predict‑update** مکان خود را پیدا می‌کند و با
**۱۱ الگوریتم** (تصادفی، حریصانه، BFS، DFS، A\*، الگوریتم ژنتیک و ...)
حرکت می‌کند.  
شامل ویرایشگر نقشه، تعیین مقصد و رابط کاربری کاملاً دو زبانه (انگلیسی و
فارسی) – **بدون هیچ وابستگی خارجی**.

## 📥 دانلود نسخهٔ اجرایی (ویندوز)

فایل `.exe` آماده از آخرین نسخهٔ منتشرشده:  
[🔽 دانلود
Robot Localization Simulator.exe](https://github.com/alireza-ghavami/ai-course-projects/tree/main/robot-localization-simulator/releases/latest/download/Robot%20Localization%20Simulator.exe)

## ✨ امکانات

- مکانیابی احتمالاتی با چرخهٔ **predict‑update**
- ۷ نقشهٔ پیش‌فرض + ویرایشگر نقشهٔ دلخواه
- ۱۱ الگوریتم حرکت (تصادفی، تصادفی جهت‌دار، حریصانه، SA، پرتو محلی، BFS،
  DFS, IDDFS, UCS, A\*, الگوریتم ژنتیک)
- تعیین مقصد و هدایت خودکار ربات
- نمایش دایره‌های باور (مکان‌های احتمالی ربات)
- کنترل گام‌به‌گام دستی یا پخش خودکار
- رابط کاربری تاریک، دو زبانه (انگلیسی / فارسی)

## 🚀 اجرا از روی کد منبع

1.  **دریافت مخزن**:

        git clone https://github.com/alireza-ghavami/ai-course-projects/tree/main/robot-localization-simulator.git
        cd robot-localization-simulator

2.  **اجرای اسکریپت** (نیاز به پایتون ۳.۷ یا بالاتر):

        python "Robot Localization Simulator.py"

هیچ بستهٔ اضافی نیاز نیست – همه چیز در کتابخانهٔ استاندارد پایتون موجود
است.

## 🔨 ساخت فایل اجرایی با PyInstaller

    pip install pyinstaller
    pyinstaller --onedir --windowed --noupx --icon="logo.png" --add-data "locale;locale" --add-data "logo.png;." "Robot Localization Simulator.py"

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