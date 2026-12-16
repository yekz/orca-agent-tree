# Agent Tree · سیشن / ٹیم / کاموں کا درخت

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Orca کی سائیڈ بار میں پروجیکٹ کے مطابق مقامی AI سیشن، ذیلی ایجنٹ اور کاموں کا درخت دیکھیں۔

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## ہارنیس انضمام

| حالت | Harness |
| --- | --- |
| مقامی میزبان | Orca |
| ✅ دستیاب | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| امیدوار (ابھی دستیاب نہیں) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR کا خیر مقدم ہے!** صرف پڑھنے کے لیے سیشن کی فہرست سے آغاز کریں۔ دیگر ہارنیس بھی شامل کر سکتے ہیں۔

[انضمام کی رہنمائی](CONTRIBUTING.md) · [PR کا سانچہ](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 یا نیا ورژن PATH میں شامل کریں۔ پلگ ان سے Agent Tree انسٹال کریں، ورکر کی اجازتیں دیکھیں اور درخت کا نشان کھولیں۔

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## عمل کی تفصیل

مکمل ایجنٹوں کے لیے ٹیم کی تعداد، کاموں کے لیے پیش رفت کی پٹی اور ٹول کالز کے لیے سیشن منتخب کریں۔ دستیاب ہونے پر ماڈل کے بعد استدلال کی سطح اور سیاق کا استعمال نظر آتا ہے۔

ریفریش کے ساتھ ترتیبات میں منتخب کریں کہ سیشن کی سطر میں Git برانچ، دور اور مراحل کی تعداد اور آؤٹ پٹ کی رفتار (tok/s) دکھائی جائے یا نہیں۔

![سیشن](media/overview.png)
![کاموں کا درخت](media/tasks.png)
![عمل کی تفصیل](media/details.png)

> ہر چار سیکنڈ میں مقامی ریکارڈ پڑھے جاتے ہیں۔ ڈیٹا اپ لوڈ نہیں ہوتا۔ اسکرین شیئر کرنے سے پہلے گفتگو کے اقتباسات دیکھیں۔

[نیا نظام شامل کریں → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
