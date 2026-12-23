# Agent Tree · الجلسات / الفريق / شجرة المهام

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

تابع جلسات الذكاء الاصطناعي المحلية والوكلاء الفرعيين وشجرة المهام حسب المشروع في شريط Orca الجانبي.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## تكاملات الأنظمة

| الحالة | Harness |
| --- | --- |
| المضيف المحلي | Orca |
| ✅ مدعوم | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| مرشّح (غير مدعوم حاليًا) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**نرحّب بطلبات الدمج (PR)!** ابدأ بقائمة جلسات للقراءة فقط. نرحّب أيضًا بأنظمة أخرى.

[دليل التكامل](CONTRIBUTING.md) · [قالب PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

أضف Python 3.10 أو أحدث إلى PATH وثبّت Agent Tree من الإضافات، ثم راجع أذونات العملية وافتح أيقونة الشجرة.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.5
```

## تفاصيل التنفيذ

اضغط على عدد أعضاء الفريق لرؤية من انتهى، وعلى شريط التقدم للمهام، وعلى الجلسة لاستدعاءات الأدوات. يظهر جهد الاستدلال واستخدام السياق بعد النموذج عند توفرهما.

من الإعدادات بجوار زر التحديث، اختر عرض فرع Git وعدد الجولات والخطوات وسرعة الإخراج (tok/s) في سطر الجلسة.

![الجلسات](media/overview.png)
![شجرة المهام](media/tasks.png)
![تفاصيل التنفيذ](media/details.png)

> تُقرأ السجلات المحلية كل أربع ثوانٍ من دون رفع البيانات. راجع مقتطفات المحادثات قبل مشاركة الشاشة.

## إضافة DSH المرافقة (اختيارية)

يتيح المشروع المنفصل `dsh-agent-tree` للسهم الصغير في صف جلسة DSH فتح تلك الجلسة تحديدًا؛ وبدونه تبقى جلسات DSH وأهدافها وفرقها وشجرات مهامها تعمل. لم تُنشر الحزمة بعد على npm أو في سوق إضافات، ولا يحتوي المستودع العام على أي مسارات خاصة بالجهاز. تم التحقق من الخطوات التالية مع DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **التفعيل**: الحزمة المثبتة حديثًا محددة افتراضيًا. تأكد من تشغيل `dsh-agent-tree` في Plugins بDSH واختر Enable now عند الحاجة.
2. **إعادة التحميل**: مع HMR يُطبق التغيير تلقائيًا؛ وإلا فأعد تشغيل DSH (أو افتح تطبيق سطح المكتب من جديد).
3. **تأكيد الاتصال**: حدّث Agent Tree وافتح الإعدادات؛ يجب أن يعرض قسم الإضافة المرافقة «متصل» والإصدار.
4. **اختبار السهم**: وسّع DSH ومرّر المؤشر فوق صف جلسة وانقر السهم على يمينه؛ يجب أن ينتقل DSH إلى تلك الجلسة.

الحالات: `ready` متصل (`status.json` بروتوكول v1 و`ready` صحيح ومحدّث خلال 6 ثوانٍ)، `offline`، `missing` غير مثبت، `incompatible`. عند الفشل تظهر رسالة وخطوات استعادة خاصة بـ DSH؛ الإضافة تنقل إلى جلسة موجودة فقط ولا تلغي الأرشفة ولا تنشئ جلسة. عطّلها من Plugins أو نفّذ `dsh plugin --profile web remove dsh-agent-tree -w`؛ المراقبة الأساسية لا تتأثر.

الاتصال محلي بالملفات فقط تحت `$DSH_HOME/dsh-agent-tree` (الافتراضي `~/.dsh/dsh-agent-tree`): بلا منفذ استماع أو مفاتيح أو نص محادثات. يحمل `request.json` v1 فقط nonce عشوائيًا من 32 حرفًا ووقت Unix بالميلي ثانية ومعرّف الجلسة الأصلي ومعرّف الأب. يعالج الخادم الطلبات السليمة الحديثة خلال 8 ثوانٍ فقط، ويرفض الإعادة، ويفضّل الأحدث، ويستبدل JSON بترميز UTF-8 استبدالًا ذريًا عبر ملفات مؤقتة.

[إضافة نظام جديد → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
