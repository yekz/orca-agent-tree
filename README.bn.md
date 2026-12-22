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
| ✅ সমর্থিত | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| প্রস্তাবিত (এখনো সমর্থিত নয়) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR স্বাগত!** শুধু পড়ার জন্য সেশন তালিকা দিয়ে শুরু করুন। অন্য হার্নেসও যোগ করতে পারেন।

[সংযোগ নির্দেশিকা](CONTRIBUTING.md) · [PR টেমপ্লেট](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 বা নতুন সংস্করণ PATH-এ যোগ করুন। প্লাগইন থেকে Agent Tree ইনস্টল করুন, ওয়ার্কারের অনুমতি দেখে গাছের আইকন খুলুন।

```sh
orca plugin install yekz/orca-agent-tree@v1.3.3
```

## কাজের বিবরণ

শেষ হওয়া এজেন্টের জন্য দলের সংখ্যা, কাজের জন্য অগ্রগতি বার এবং টুল কলের জন্য সেশন বেছে নিন। তথ্য থাকলে মডেলের পরে যুক্তির মাত্রা ও প্রসঙ্গের ব্যবহার দেখা যাবে।

রিফ্রেশ বোতামের পাশের সেটিংস থেকে সেশনের সারিতে Git শাখা, পালা ও ধাপের সংখ্যা এবং আউটপুটের গতি (tok/s) দেখাবেন কি না বেছে নিন।

![সেশন](media/overview.png)
![কাজের গাছ](media/tasks.png)
![কাজের বিবরণ](media/details.png)

> প্রতি চার সেকেন্ডে স্থানীয় রেকর্ড পড়ে, তথ্য আপলোড করে না। স্ক্রিন শেয়ারের আগে কথোপকথনের অংশ দেখে নিন।

## DSH সহায়ক প্লাগইন (ঐচ্ছিক)

আলাদা প্রকল্প `dsh-agent-tree` ইনস্টল করলে DSH সেশন সারির ছোট তীর দিয়ে ঠিক সেই সেশন খোলা যায়; এটি ছাড়াও DSH সেশন, লক্ষ্য, দল ও কাজের গাছ কাজ করে। প্যাকেজটি এখনও npm বা প্লাগইন মার্কেটপ্লেসে প্রকাশিত নয় এবং প্রকাশ্য রিপোজিটরিতে কোনো ব্যক্তিগত মেশিন পথ নেই। নিচের ধাপগুলো DSH 0.3.0-এ যাচাই করা হয়েছে।

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **সক্রিয় করুন**: নতুন ইনস্টল করা বান্ডেল ডিফল্টে নির্বাচিত থাকে। DSH-এর Plugins-এ `dsh-agent-tree` চালু আছে নিশ্চিত করুন, দরকার হলে Enable now বেছে নিন।
2. **পুনরায় লোড**: HMR চালু থাকলে পরিবর্তন নিজে থেকে 적용 হয়; না থাকলে DSH পুনরায় শুরু করুন (ডেস্কটপ অ্যাপ আবার খুলুন)।
3. **অনলাইন নিশ্চিত করুন**: Agent Tree রিফ্রেশ করে সেটিংস খুলুন; সহায়ক প্লাগইন অংশে অনলাইন ও সংস্করণ দেখা উচিত।
4. **তীর পরীক্ষা করুন**: DSH খুলে সেশন সারিতে মাউস নিয়ে ডানদিকের তীরে ক্লিক করুন; DSH সেই সেশনে যাবে।

অবস্থা: `ready` অনলাইন (`status.json` প্রোটোকল v1, `ready` সত্য এবং 6 সেকেন্ডে হালনাগাদ), `offline`, `missing` ইনস্টল নেই, `incompatible`. ব্যর্থতায় DSH-নির্দিষ্ট বার্তা ও পুনরুদ্ধারের ধাপ দেখায়; সহায়ক প্লাগইন শুধু বিদ্যমান সেশনে যায়, আর্কাইভ খোলে না বা নতুন সেশন তৈরি করে না। DSH Plugins-এ বন্ধ করুন বা `dsh plugin --profile web remove dsh-agent-tree -w` চালান; মৌলিক পর্যবেক্ষণ অক্ষত থাকে।

যোগাযোগ শুধু `$DSH_HOME/dsh-agent-tree` (ডিফল্ট `~/.dsh/dsh-agent-tree`)-এর অধীনে স্থানীয় ফাইল IPC: কোনো শোনা পোর্ট, কী বা চ্যাট টেক্সট নেই। প্রোটোকল v1 `request.json`-এ কেবল ৩২ অক্ষরের র‍্যান্ডম nonce, Unix মিলিসেকেন্ড সময়, মূল সেশন ID ও প্যারেন্ট ID থাকে। সার্ভার কেবল 8 সেকেন্ডের মধ্যে বৈধ নতুন অনুরোধ প্রক্রিয়া করে, পুনরাবৃত্তি প্রত্যাখ্যান করে, নতুনটিকে অগ্রাধিকার দেয় এবং অস্থায়ী ফাইলের মাধ্যমে UTF-8 JSON পারমাণবিকভাবে প্রতিস্থাপন করে।

[নতুন সিস্টেম যোগ করুন → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
