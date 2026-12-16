# Agent Tree · Sesi / Tim / Pohon tugas

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Pantau sesi AI lokal, subagen, dan pohon tugas per proyek di bilah sisi Orca.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## Integrasi harness

| Status | Harness |
| --- | --- |
| Host lokal | Orca |
| ✅ Didukung | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| Kandidat (belum didukung) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR sangat diterima!** Mulailah dengan daftar sesi hanya baca. Integrasi lain juga diterima.

[Panduan integrasi](CONTRIBUTING.md) · [Templat PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Tambahkan Python 3.10 atau lebih baru ke PATH. Pasang Agent Tree dari menu plugin, tinjau izin proses dan buka ikon pohon.

```sh
orca plugin install yekz/orca-agent-tree@v1.0.5
```

## Detail eksekusi

Klik jumlah anggota untuk melihat agen yang selesai, bilah kemajuan untuk tugas, atau sesi untuk panggilan alat. Tingkat penalaran dan penggunaan konteks muncul setelah model jika tersedia.

Gunakan pengaturan di samping tombol Segarkan untuk menampilkan cabang Git, jumlah putaran dan langkah, serta kecepatan keluaran (tok/s) pada baris sesi.

![Sesi](media/overview.png)
![Pohon tugas](media/tasks.png)
![Detail eksekusi](media/details.png)

> Catatan lokal dibaca setiap empat detik tanpa diunggah. Periksa cuplikan percakapan sebelum berbagi layar.

[Tambahkan sistem baru → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
