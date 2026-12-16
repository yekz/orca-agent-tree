# Agent Tree · Oturumlar / Ekip / Görev ağacı

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Orca kenar çubuğunda yerel yapay zekâ oturumlarını, alt ajanları ve görev ağaçlarını projeye göre izleyin.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Harness entegrasyonları

| Durum | Harness |
| --- | --- |
| Yerel ana sistem | Orca |
| ✅ Desteklenenler | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Adaylar (henüz desteklenmiyor) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR’lerinizi bekliyoruz!** Salt okunur bir oturum listesiyle başlayabilirsiniz. Diğer entegrasyonlara da açığız.

[Entegrasyon kılavuzu](CONTRIBUTING.md) · [PR şablonu](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 veya üstünü PATH’e ekleyin. Eklentilerden Agent Tree’yi kurun, işlem izinlerini inceleyin ve ağaç simgesini açın.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.4
```

## Yürütme ayrıntıları

Biten ajanlar için ekip sayısına, görevler için çubuğa, araç çağrıları için oturuma tıklayın. Varsa modelden sonra akıl yürütme düzeyi ve bağlam kullanımı görünür.

Yenile düğmesinin yanındaki ayarlardan oturum satırında Git dalını, tur ve adım sayılarını ve çıktı hızını (tok/s) gösterebilirsiniz.

![Oturumlar](media/overview.png)
![Görev ağacı](media/tasks.png)
![Yürütme ayrıntıları](media/details.png)

> Yerel kayıtları dört saniyede bir okur, veri yüklemez. Ekranı paylaşmadan önce sohbet alıntılarını kontrol edin.

[Yeni bir sistem ekleyin → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
