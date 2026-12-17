# Agent Tree · সেশন / দল / কাজের গাছ

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Orca সাইডবারে প্রকল্প অনুযায়ী স্থানীয় AI সেশন, উপ-এজেন্ট ও কাজের গাছ দেখুন।

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## হার্নেস সংযোগ

| অবস্থা | Harness |
| --- | --- |
| স্থানীয় হোস্ট | Orca |
| ✅ সমর্থিত | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| প্রস্তাবিত (এখনো সমর্থিত নয়) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR স্বাগত!** শুধু পড়ার জন্য সেশন তালিকা দিয়ে শুরু করুন। অন্য হার্নেসও যোগ করতে পারেন।

[সংযোগ নির্দেশিকা](CONTRIBUTING.md) · [PR টেমপ্লেট](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 বা নতুন সংস্করণ PATH-এ যোগ করুন। প্লাগইন থেকে Agent Tree ইনস্টল করুন, ওয়ার্কারের অনুমতি দেখে গাছের আইকন খুলুন।

```sh
orca plugin install yekz/orca-agent-tree@v1.2.1
```

## কাজের বিবরণ

শেষ হওয়া এজেন্টের জন্য দলের সংখ্যা, কাজের জন্য অগ্রগতি বার এবং টুল কলের জন্য সেশন বেছে নিন। তথ্য থাকলে মডেলের পরে যুক্তির মাত্রা ও প্রসঙ্গের ব্যবহার দেখা যাবে।

রিফ্রেশ বোতামের পাশের সেটিংস থেকে সেশনের সারিতে Git শাখা, পালা ও ধাপের সংখ্যা এবং আউটপুটের গতি (tok/s) দেখাবেন কি না বেছে নিন।

![সেশন](media/overview.png)
![কাজের গাছ](media/tasks.png)
![কাজের বিবরণ](media/details.png)

> প্রতি চার সেকেন্ডে স্থানীয় রেকর্ড পড়ে, তথ্য আপলোড করে না। স্ক্রিন শেয়ারের আগে কথোপকথনের অংশ দেখে নিন।

[নতুন সিস্টেম যোগ করুন → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
