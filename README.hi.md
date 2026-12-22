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
| ✅ समर्थित | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| संभावित (अभी समर्थित नहीं) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR का स्वागत है!** केवल पढ़ने योग्य सत्र सूची से शुरुआत करें। अन्य हार्नेस भी जोड़ सकते हैं।

[एकीकरण गाइड](CONTRIBUTING.md) · [PR टेम्पलेट](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 या नया संस्करण PATH में जोड़ें। प्लगइन से Agent Tree स्थापित करें, वर्कर की अनुमतियाँ जाँचें और पेड़ का चिह्न खोलें।

```sh
orca plugin install yekz/orca-agent-tree@v1.3.4
```

## निष्पादन विवरण

पूर्ण एजेंट देखने के लिए टीम की संख्या, कार्यों के लिए प्रगति पट्टी और टूल कॉल के लिए सत्र चुनें। उपलब्ध होने पर मॉडल के बाद तर्क का स्तर और संदर्भ उपयोग दिखते हैं।

रीफ़्रेश के पास सेटिंग में चुनें कि सत्र की पंक्ति में Git शाखा, चक्र और चरणों की संख्या तथा आउटपुट गति (tok/s) दिखानी है या नहीं।

![सत्र](media/overview.png)
![कार्य वृक्ष](media/tasks.png)
![निष्पादन विवरण](media/details.png)

> हर चार सेकंड में स्थानीय रिकॉर्ड पढ़े जाते हैं। डेटा अपलोड नहीं होता। स्क्रीन साझा करने से पहले बातचीत के अंश जाँचें।

## DSH साथी प्लगइन (वैकल्पिक)

अलग प्रोजेक्ट `dsh-agent-tree` इंस्टॉल करने पर DSH सत्र पंक्ति के छोटे तीर से ठीक वही सत्र खुलता है; इसके बिना भी DSH सत्र, लक्ष्य, टीम और कार्य-वृक्ष काम करते रहते हैं। यह पैकेज अभी npm या प्लगइन मार्केटप्लेस पर प्रकाशित नहीं है, और सार्वजनिक रिपॉज़िटरी में कोई निजी मशीन पथ नहीं है। नीचे के चरण DSH 0.3.0 पर जाँचे गए हैं।

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **सक्षम करें**: नया इंस्टॉल किया गया बंडल डिफ़ॉल्ट रूप से चयनित होता है। DSH के Plugins में `dsh-agent-tree` चालू है इसकी पुष्टि करें और ज़रूरत हो तो Enable now चुनें।
2. **पुनः लोड**: HMR चालू हो तो परिवर्तन अपने आप लागू होता है; अन्यथा DSH पुनः आरंभ करें (डेस्कटॉप ऐप फिर से खोलें)।
3. **ऑनलाइन पुष्टि**: Agent Tree रीफ़्रेश करें और सेटिंग्स खोलें; साथी प्लगइन अनुभाग में ऑनलाइन और संस्करण दिखना चाहिए।
4. **तीर जाँचें**: DSH खोलें, सत्र पंक्ति पर माउस लाएँ और दाईं ओर के तीर पर क्लिक करें; DSH उसी सत्र पर जाना चाहिए।

स्थितियाँ: `ready` ऑनलाइन (`status.json` प्रोटोकॉल v1, `ready` सत्य और 6 सेकंड में ताज़ा), `offline`, `missing` इंस्टॉल नहीं, `incompatible`. विफलता पर DSH-विशिष्ट संदेश और पुनर्प्राप्ति चरण दिखते हैं; साथी प्लगइन केवल मौजूदा सत्र पर जाता है, अर्काइव नहीं खोलता और नया सत्र नहीं बनाता। DSH Plugins में बंद करें या `dsh plugin --profile web remove dsh-agent-tree -w` चलाएँ; बुनियादी निगरानी प्रभावित नहीं होती।

संचार केवल `$DSH_HOME/dsh-agent-tree` (डिफ़ॉल्ट `~/.dsh/dsh-agent-tree`) के अंतर्गत स्थानीय फ़ाइल IPC है: कोई सुनने वाला पोर्ट, कुंजी या चैट पाठ नहीं। प्रोटोकॉल v1 का `request.json` केवल 32 वर्णों का यादृच्छिक nonce, Unix मिलीसेकंड समय, मूल सत्र ID और पैरेंट ID रखता है। सर्वर केवल 8 सेकंड के भीतर के ताज़ा वैध अनुरोध संसाधित करता है, दोहराव अस्वीकार करता है, नवीनतम को प्राथमिकता देता है और UTF-8 JSON को अस्थायी फ़ाइलों से परमाणु रूप से बदलता है।

[नया सिस्टम जोड़ें → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
