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
| ✅ دستیاب | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| امیدوار (ابھی دستیاب نہیں) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR کا خیر مقدم ہے!** صرف پڑھنے کے لیے سیشن کی فہرست سے آغاز کریں۔ دیگر ہارنیس بھی شامل کر سکتے ہیں۔

[انضمام کی رہنمائی](CONTRIBUTING.md) · [PR کا سانچہ](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 یا نیا ورژن PATH میں شامل کریں۔ پلگ ان سے Agent Tree انسٹال کریں، ورکر کی اجازتیں دیکھیں اور درخت کا نشان کھولیں۔

```sh
orca plugin install yekz/orca-agent-tree@v1.3.0
```

## عمل کی تفصیل

مکمل ایجنٹوں کے لیے ٹیم کی تعداد، کاموں کے لیے پیش رفت کی پٹی اور ٹول کالز کے لیے سیشن منتخب کریں۔ دستیاب ہونے پر ماڈل کے بعد استدلال کی سطح اور سیاق کا استعمال نظر آتا ہے۔

ریفریش کے ساتھ ترتیبات میں منتخب کریں کہ سیشن کی سطر میں Git برانچ، دور اور مراحل کی تعداد اور آؤٹ پٹ کی رفتار (tok/s) دکھائی جائے یا نہیں۔

![سیشن](media/overview.png)
![کاموں کا درخت](media/tasks.png)
![عمل کی تفصیل](media/details.png)

> ہر چار سیکنڈ میں مقامی ریکارڈ پڑھے جاتے ہیں۔ ڈیٹا اپ لوڈ نہیں ہوتا۔ اسکرین شیئر کرنے سے پہلے گفتگو کے اقتباسات دیکھیں۔

## DSH ساتھی پلگ ان (اختیاری)

الگ پروجیکٹ `dsh-agent-tree` انسٹال کرنے پر DSH سیشن قطار کا چھوٹا تیر ٹھیک اسی سیشن کو کھولتا ہے؛ اس کے بغیر بھی DSH سیشنز، اہداف، ٹیمیں اور ٹاسک درخت کام کرتے رہتے ہیں۔ یہ پیکج ابھی npm یا پلگ ان مارکیٹ پلیس پر شائع نہیں ہوا اور عوامی ریپوزٹری میں کوئی ذاتی مشینی راستہ نہیں ہے۔ نیچے کے مراحل DSH 0.3.0 پر جانچے گئے ہیں۔

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **فعال کریں**: نیا انسٹال شدہ بنڈل ڈیفالٹ طور پر منتخب ہوتا ہے۔ DSH کے Plugins میں `dsh-agent-tree` کھلا ہونے کی تصدیق کریں اور ضرورت ہو تو Enable now منتخب کریں۔
2. **ری لوڈ**: HMR فعال ہو تو تبدیلی خودکار لاگو ہوتی ہے؛ ورنہ DSH دوبارہ شروع کریں (ڈیسک ٹاپ ایپ دوبارہ کھولیں)۔
3. **آن لائن تصدیق**: Agent Tree ریفریش کریں اور سیٹنگز کھولیں؛ ساتھی پلگ ان حصے میں آن لائن اور ورژن نظر آنا چاہیے۔
4. **تیر جانچیں**: DSH گروپ کھولیں، سیشن قطار پر ماؤس لائیں اور دائیں طرف کے تیر پر کلک کریں؛ DSH اسی سیشن پر منتقل ہونا چاہیے۔

حالتیں: `ready` آن لائن (`status.json` پروٹوکول v1، `ready` درست اور 6 سیکنڈ میں تازہ)، `offline`، `missing` انسٹال نہیں، `incompatible`. ناکامی پر DSH کے لیے مخصوص پیغام اور بحالی کے مراحل دکھتے ہیں؛ ساتھی پلگ ان صرف موجود سیشن پر جاتا ہے، آرکائیو نہیں کھولتا اور نہ نیا سیشن بناتا ہے۔ DSH Plugins میں بند کریں یا `dsh plugin --profile web remove dsh-agent-tree -w` چلائیں؛ بنیادی نگرانی متاثر نہیں ہوتی۔

مواصلات صرف `$DSH_HOME/dsh-agent-tree` (ڈیفالٹ `~/.dsh/dsh-agent-tree`) کے تحت مقامی فائل IPC ہے: کوئی سننے والا پورٹ، کنجی یا چیٹ متن نہیں۔ پروٹوکول v1 کا `request.json` صرف 32 حروف کا بے ترتیب nonce، Unix ملی سیکنڈ وقت، اصل سیشن ID اور پیرنٹ ID رکھتا ہے۔ سرور صرف 8 سیکنڈ کے اندر درست تازہ درخواستیں سنبھالتا ہے، دہرائی مسترد کرتا ہے، تازہ ترین کو ترجیح دیتا ہے اور UTF-8 JSON کو عارضی فائلوں سے ایٹمک طور پر بدلتا ہے۔

[نیا نظام شامل کریں → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
