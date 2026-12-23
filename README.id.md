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
| ✅ Didukung | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| Kandidat (belum didukung) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR sangat diterima!** Mulailah dengan daftar sesi hanya baca. Integrasi lain juga diterima.

[Panduan integrasi](CONTRIBUTING.md) · [Templat PR](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Tambahkan Python 3.10 atau lebih baru ke PATH. Pasang Agent Tree dari menu plugin, tinjau izin proses dan buka ikon pohon.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.5
```

## Detail eksekusi

Klik jumlah anggota untuk melihat agen yang selesai, bilah kemajuan untuk tugas, atau sesi untuk panggilan alat. Tingkat penalaran dan penggunaan konteks muncul setelah model jika tersedia.

Gunakan pengaturan di samping tombol Segarkan untuk menampilkan cabang Git, jumlah putaran dan langkah, serta kecepatan keluaran (tok/s) pada baris sesi.

![Sesi](media/overview.png)
![Pohon tugas](media/tasks.png)
![Detail eksekusi](media/details.png)

> Catatan lokal dibaca setiap empat detik tanpa diunggah. Periksa cuplikan percakapan sebelum berbagi layar.

## Plugin pendamping DSH (opsional)

Proyek terpisah `dsh-agent-tree` membuat panah kecil pada baris sesi DSH dapat membuka sesi tersebut; tanpanya sesi, tujuan, tim, dan pohon tugas DSH tetap berfungsi. Paket ini belum terbit di npm atau marketplace plugin, dan repositori publik tidak memuat path privat mesin. Langkah berikut sudah diverifikasi pada DSH 0.3.0.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **Aktifkan**: paket yang baru dipasang dipilih secara bawaan. Pastikan `dsh-agent-tree` aktif di Plugins DSH dan pilih Aktifkan sekarang jika perlu.
2. **Muat ulang**: dengan HMR aktif perubahan langsung berlaku; jika tidak, mulai ulang DSH (buka ulang aplikasi desktop).
3. **Pastikan online**: segarkan Agent Tree dan buka pengaturan; bagian plugin pendamping harus menampilkan Online dan versinya.
4. **Uji panah**: buka grup DSH, arahkan kursor ke baris sesi, lalu klik panah di kanan; DSH harus beralih ke sesi itu.

Status: `ready` online (`status.json` protokol v1, `ready` benar dan diperbarui dalam 6 detik), `offline`, `missing` belum terpasang, `incompatible`. Kegagalan menampilkan petunjuk dan langkah pemulihan khusus DSH; plugin pendamping hanya bernavigasi ke sesi yang ada dan tidak pernah membatalkan arsip atau membuat sesi. Nonaktifkan di Plugins DSH atau jalankan `dsh plugin --profile web remove dsh-agent-tree -w`; pemantauan dasar tidak terpengaruh.

Komunikasi hanya IPC berkas lokal di `$DSH_HOME/dsh-agent-tree` (bawaan `~/.dsh/dsh-agent-tree`): tanpa port mendengarkan, kunci, dan teks obrolan. `request.json` protokol v1 hanya membawa nonce acak 32 karakter, waktu Unix milidetik, ID sesi asli, dan ID induk. Server hanya memproses permintaan valid yang segar (8 detik), menolak pengulangan, mengutamakan yang terbaru, dan mengganti JSON UTF-8 secara atomik lewat berkas sementara.

[Tambahkan sistem baru → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
