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
| ✅ مدعوم | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| مرشّح (غير مدعوم حاليًا) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**نرحّب بطلبات الدمج (PR)!** ابدأ بقائمة جلسات للقراءة فقط. نرحّب أيضًا بأنظمة أخرى.

[دليل التكامل](CONTRIBUTING.md) · [قالب PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

أضف Python 3.10 أو أحدث إلى PATH وثبّت Agent Tree من الإضافات، ثم راجع أذونات العملية وافتح أيقونة الشجرة.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## تفاصيل التنفيذ

اضغط على عدد أعضاء الفريق لرؤية من انتهى، وعلى شريط التقدم للمهام، وعلى الجلسة لاستدعاءات الأدوات. يظهر جهد الاستدلال واستخدام السياق بعد النموذج عند توفرهما.

من الإعدادات بجوار زر التحديث، اختر عرض فرع Git وعدد الجولات والخطوات وسرعة الإخراج (tok/s) في سطر الجلسة.

![الجلسات](media/overview.png)
![شجرة المهام](media/tasks.png)
![تفاصيل التنفيذ](media/details.png)

> تُقرأ السجلات المحلية كل أربع ثوانٍ من دون رفع البيانات. راجع مقتطفات المحادثات قبل مشاركة الشاشة.

[إضافة نظام جديد → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
