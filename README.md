# AI Business Manager

لوحة عربية لإدارة مشروع محتوى رقمي، مع Backend خاص بقناة FutureDecoded.

## FutureDecoded — ما هو متاح الآن
- Vercel API لإنتاج مسودة Shorts إنجليزية عبر Gemini.
- جلب بيانات عامة من YouTube عند تهيئة YouTube Data API key.
- نقطة API محمية لإعادة صياغة المسودة وفق ملاحظات المراجع: `POST /api/futuredecoded/revise`.
- Renderer محلي في Termux باستخدام FFmpeg وEdge TTS لإنتاج MP4 عمودي بعناوين وترجمة.
- إرسال اختياري للفيديو عبر WhatsApp Cloud API من Termux عند تهيئة بيانات Meta.
- MacroDroid helper يفتح قائمة مشاركة Android كبديل محلي يدوي.

## النشر والموافقة
- لا يوجد نشر تلقائي.
- لا يوجد YouTube OAuth مهيأ حالياً، ولذلك رفع الفيديو إلى القناة غير متاح.
- لا توجد WhatsApp Cloud API credentials مهيأة حالياً؛ ملف المثال في `termux/whatsapp.env.example`.
- WhatsApp Cloud API لا يفعّل استقبال ردود الموافقة تلقائياً وحده؛ يلزم إعداد تطبيق Meta وWebhook عام وتخزين حالة آمن.
- إعادة التعديل متاحة عبر API، لكن لا توجد بعد دورة حالة دائمة تربط رسالة WhatsApp بالمسودة والفيديو.
- بيانات YouTube Analytics الخاصة تتطلب OAuth وموافقة مالك القناة؛ المفتاح العام لا يتيحها.

## Termux
شغّل `termux/setup.sh` لتثبيت FFmpeg وPython وEdge TTS ونسخ أدوات الرندر والإرسال.
- `start.sh`: يطلب مسودة من Vercel ثم ينتج MP4.
- `run_pipeline.sh`: يرندر ويحفظ الملف في Movies/FutureDecoded؛ ويرسل عبر WhatsApp Cloud API فقط إذا كان ملف الإعداد موجوداً.
- `send_whatsapp.sh`: يرفع MP4 ويرسله عبر Meta Cloud API.

لا تضع أسراراً في GitHub أو المحادثات. لا يمكن إكمال الربط النهائي من دون تفويض مالك حساب Meta وGoogle، أو الوصول إلى الهاتف لتثبيت الماكرو ومنح الأذونات.

## لوحة الإدارة القديمة
تحتوي على واجهة RTL ومهام ومحتوى وموافقات وملخص مالي محلي ومساعد Gemini عبر Cloudflare Worker. بياناتها محفوظة في LocalStorage وليست قاعدة بيانات سحابية مشتركة.
