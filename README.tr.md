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
| ✅ Desteklenenler | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Adaylar (henüz desteklenmiyor) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR’lerinizi bekliyoruz!** Salt okunur bir oturum listesiyle başlayabilirsiniz. Diğer entegrasyonlara da açığız.

[Entegrasyon kılavuzu](CONTRIBUTING.md) · [PR şablonu](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 veya üstünü PATH’e ekleyin. Eklentilerden Agent Tree’yi kurun, işlem izinlerini inceleyin ve ağaç simgesini açın.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.2
```

## Yürütme ayrıntıları

Biten ajanlar için ekip sayısına, görevler için çubuğa, araç çağrıları için oturuma tıklayın. Varsa modelden sonra akıl yürütme düzeyi ve bağlam kullanımı görünür.

Yenile düğmesinin yanındaki ayarlardan oturum satırında Git dalını, tur ve adım sayılarını ve çıktı hızını (tok/s) gösterebilirsiniz.

![Oturumlar](media/overview.png)
![Görev ağacı](media/tasks.png)
![Yürütme ayrıntıları](media/details.png)

> Yerel kayıtları dört saniyede bir okur, veri yüklemez. Ekranı paylaşmadan önce sohbet alıntılarını kontrol edin.

## DSH yardımcı eklentisi (isteğe bağlı)

Ayrı `dsh-agent-tree` projesi, bir DSH oturum satırındaki küçük okla tam olarak o oturumu açmayı sağlar; kurulmazsa DSH oturumları, hedefler, ekipler ve görev ağaçları çalışmaya devam eder. Paket henüz npm'de veya bir eklenti mağazasında yayımlanmadı ve herkese açık depoda makineye özel gizli yollar bulunmaz. Aşağıdaki adımlar DSH 0.3.0 ile doğrulandı.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Etkinleştir**: yeni kurulan paket varsayılan olarak seçilidir. DSH Eklentiler'de `dsh-agent-tree`'nin açık olduğunu doğrulayın, gerekirse Şimdi etkinleştir'i seçin.
2. **Yeniden yükle**: HMR açıksa değişiklik otomatik uygulanır; değilse DSH'yi yeniden başlatın (masaüstü uygulamasını yeniden açın).
3. **Çevrimiçi doğrula**: Agent Tree'yi yenileyip ayarları açın; yardımcı eklenti bölümü Çevrimiçi ve sürümü göstermelidir.
4. **Oku test et**: DSH'yi genişletin, bir oturum satırının üzerine gelin ve sağdaki oka tıklayın; DSH o oturuma geçmelidir.

Durumlar: `ready` çevrimiçi (`status.json` protokol v1, `ready` doğru ve 6 saniye içinde güncel), `offline`, `missing` kurulu değil, `incompatible`. Hata olursa DSH'ye özel bir uyarı ve kurtarma adımları gösterilir; eklenti yalnızca var olan oturuma gider, arşivden çıkarmaz veya oturum oluşturmaz. DSH Eklentiler'de kapatın ya da `dsh plugin --profile web remove dsh-agent-tree -w` çalıştırın; temel izleme etkilenmez.

İletişim yalnızca `$DSH_HOME/dsh-agent-tree` (varsayılan `~/.dsh/dsh-agent-tree`) altındaki yerel dosya IPC'sidir: dinleme portu, anahtar ve sohbet metni yoktur. Protokol v1 `request.json` yalnızca 32 karakterlik rastgele nonce, Unix milisaniye zamanı, ham oturum ID'si ve üst ID'yi taşır. Sunucu yalnızca 8 saniye içindeki geçerli yeni istekleri işler, tekrarları reddeder, en yenisini tercih eder ve UTF-8 JSON'u geçici dosyalarla atomik olarak değiştirir.

[Yeni bir sistem ekleyin → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
