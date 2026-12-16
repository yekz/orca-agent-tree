# Agent Tree · सत्र / टीम / कार्य वृक्ष

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Orca के साइडबार में प्रोजेक्ट के अनुसार स्थानीय AI सत्र, उप-एजेंट और कार्य वृक्ष देखें।

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## हार्नेस एकीकरण

| स्थिति | Harness |
| --- | --- |
| स्थानीय होस्ट | Orca |
| ✅ समर्थित | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| संभावित (अभी समर्थित नहीं) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR का स्वागत है!** केवल पढ़ने योग्य सत्र सूची से शुरुआत करें। अन्य हार्नेस भी जोड़ सकते हैं।

[एकीकरण गाइड](CONTRIBUTING.md) · [PR टेम्पलेट](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 या नया संस्करण PATH में जोड़ें। प्लगइन से Agent Tree स्थापित करें, वर्कर की अनुमतियाँ जाँचें और पेड़ का चिह्न खोलें।

```sh
orca plugin install yekz/orca-agent-tree@v1.0.1
```

## निष्पादन विवरण

पूर्ण एजेंट देखने के लिए टीम की संख्या, कार्यों के लिए प्रगति पट्टी और टूल कॉल के लिए सत्र चुनें। उपलब्ध होने पर मॉडल के बाद तर्क का स्तर और संदर्भ उपयोग दिखते हैं।

रीफ़्रेश के पास सेटिंग में चुनें कि सत्र की पंक्ति में Git शाखा, चक्र और चरणों की संख्या तथा आउटपुट गति (tok/s) दिखानी है या नहीं।

![सत्र](media/overview.png)
![कार्य वृक्ष](media/tasks.png)
![निष्पादन विवरण](media/details.png)

> हर चार सेकंड में स्थानीय रिकॉर्ड पढ़े जाते हैं। डेटा अपलोड नहीं होता। स्क्रीन साझा करने से पहले बातचीत के अंश जाँचें।

[नया सिस्टम जोड़ें → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
