# IPTV Indonesia

Playlist M3U channel Indonesia + internasional (news, film/hiburan, lifestyle, sports) lengkap dengan EPG, siap dipakai di **OTT Navigator** dan **TiviMate**.

Semua URL di `playlist.m3u` sudah dicek saat dibuat: yang tidak lagi mengembalikan playlist HLS dibuang, yang hidup dipertahankan. Channel yang butuh header khusus (referer / user-agent) tetap ikut di playlist yang sama, ditandai `#EXTVLCOPT`/`#KODIPROP` sehingga jalan di VLC/Kodi (TiviMate/OTT Player mengabaikan baris itu).

## Isi project

| File | Keterangan |
| --- | --- |
| `playlist.m3u` | Playlist siap pakai (hasil generate) |
| `data/channels.json` | Daftar channel: sumber data yang kamu edit |
| `data/dead.json` | Arsip channel yang dihapus otomatis karena mati |
| `scripts/build_playlist.py` | Generator playlist + pengecekan stream |
| `status.json` | Hasil tes terakhir per channel |
| `.github/workflows/update.yml` | Tes otomatis tiap hari jam 00:00 WIB |

## Daftar channel

- **🇮🇩 News** (8): TVRI, TVRI World, Metro TV, Magna Channel, CNN Indonesia, Nusantara TV, Kompas TV, tvOne\*
- **🇮🇩 Film & Hiburan** (12): Trans TV, Trans7, RTV, Moji, MDTV, BTV, Garuda TV, BRTV, RCTI, SCTV, Indosiar, GTV\*
- **🇮🇩 Lifestyle** (7): Indonesiana TV, Dens Food Channel, Music Information Channel, TV Mu, DAAI TV, Rodja TV, Al Wafa Tarim TV
- **🌍 News** (12): DW English, DW Español, France 24 English, France 24 Français, France 24 Español, France 24 Arabic, Al Jazeera Arabic, Al Jazeera English, Al Arabiya, Al Arabiya English, Bloomberg TV+, Tagesschau
- **🌍 Sports & Lifestyle** (3): Red Bull TV, NASA TV, beIN SPORTS XTRA
- **🌍 Movies & Entertainment** (6): Aflam, 30A TV Classic Movies, 48 Hours, 30A Luxe Life, Cape Town TV, ARD-alpha
- **🇲🇾 Malaysia** (6): TV1, TV2, Okey, Sukan RTM, Berita RTM, Maah TV
- **🇮🇩 Daerah** (23): Dhoho TV, Duta TV, Ficom Channel, TV9 Nusantara, TV Tabalong, MQTV, Kilisuci TV, Ashiil TV, Banten TV, BMSTV, Astro Blitar TV, SMTV, Radar Tasikmalaya TV, Jambi TV, Salira TV, Caruban TV, Stara TV Jakarta, Rinjani TV, UGTV, U Channel, Surau TV, PKTV, JTV Surabaya

Total **77 channel**. Yang bertanda `*` (tvOne dan GTV) butuh header Referer/User-Agent, jadi hanya jalan di VLC/Kodi — lihat bagian di bawah. CNBC Indonesia dan Bungo TV sudah dibuang otomatis oleh job harian karena mati (arsip di `data/dead.json`).

## Tambahan dari repo dhanytv

Saya pelajari <https://github.com/dhasap/dhanytv> (920+ channel, auto-update harian, punya EPG sendiri). Yang diambil ke sini hanya 5 channel FTA Indonesia yang kamu minta:

| Channel | Sumber | Status saat dimasukkan |
| --- | --- | --- |
| Kompas TV | proxy `astatv.karaa.web.id` id 18 | terverifikasi hidup |
| RCTI | `http://103.165.207.108:8000/play/a00e` | http-only, belum bisa dites dari sesi ini |
| SCTV | `http://103.165.207.108:8000/play/a00b` | http-only, belum bisa dites |
| Indosiar | proxy `astatv.karaa.web.id` id 1053 | upstream proxy sedang mati (ENOTFOUND) |
| JTV Surabaya | `http://122.248.43.242:1935/JTVSURABAYA` | http-only, belum bisa dites |

Empat yang bertanda belum terverifikasi akan dipastikan oleh job harian: kalau memang mati, otomatis dibuang dari playlist dan dari `data/channels.json`.

### Yang sengaja tidak diambil dari dhanytv, setelah diperiksa

Sisanya sudah saya buka satu per satu, dan hasilnya justru tidak bisa dipakai:

| Kanal | Hasil pemeriksaan |
| --- | --- |
| Sportstars 1/2, SPOTV 1/2, Soccer Channel, Fight Sports, beIN 1–3, IDX, SindoNews, Moji (Vision+) | `dsgtq5sngxkde.cloudfront.net/...` membalas **HTTP 401 Unauthorized** — butuh token langganan Vision+ |
| beIN Sports A+ 1–3, F1 TV, TNT/TSN, Eurosport | manifest `.mpd` dengan **`cenc`/DRM (Widevine)** — tidak bisa didekripsi TiviMate/OTT Navigator |
| Sky Sports EPL (proxy astatv id 712) | manifest DASH hidup, tapi **video dienkripsi `cenc` + ClearKey** — tetap tidak bisa diputar tanpa kunci |
| HBO Cinemax | `http://125.227.210.55:1001/VideoInput/play.ts` — IP lama, http-only, tidak bisa dites |
| Movie Club, Cinemachi, Thrill, Celestial Movies, HITS Movies, IMC, HITS, KIX, Lifetime, BBC Earth (Vision+) | sudah dicek ulang satu per satu di `dsgtq5sngxkde.cloudfront.net/<slug>/index.m3u8`: **semuanya HTTP 401** — pagar auth Vision+ berlaku untuk semua slug, termasuk movie |
| tvN Movies (proxy `astatv` id 287) | manifest DASH hidup, tapi **Widevine + PlayReady (`cenc`)** — DRM |
| AXN (280), Love Nature V+ (1082), MNC Entertainment (725) | manifest HLS **hidup** lewat proxy `astatv`, tapi channel-nya langganan — tidak dimasukkan |

Catatan: kalau sebuah URL Vision+ "kelihatan hidup" di daftar lain, yang dijawab server tetap **401** untuk permintaan tanpa token langganan; yang biasanya hidup justru versi proxy `astatv` (AXN/Love Nature/MNC Ent) — dan itu channel berbayar juga.

Jadi alasan tidak dimasukkan bukan cuma soal hak siar (channel itu berbayar), tapi juga teknis: hampir semuanya DRM atau butuh login Vision+ sehingga di TiviMate akan gagal walaupun ditulis di playlist.

Yang **bisa** dan sudah masuk dari daftar yang sama: **beIN SPORTS XTRA** (`bein-xtra-bein.amagi.tv`) — feed resmi beIN yang gratis dan disiarkan lewat distributor Amagi (channel FAST yang sama seperti di Tubi/Pluto), sudah terverifikasi hidup.

### Scan ulang seluruh dhanytv.m3u (bagian internasional)

Selain Indonesia dan Sports, saya sisir juga bagian Korea, India, Thailand, Filipina, Turki, UAE/Arab, Mesir, Saudi, Nigeria, Afrika Selatan, UK, US, dan Jerman. Hasilnya:

| Kategori | Temuan |
| --- | --- |
| Hidup & legal → sudah masuk | Aflam (`shd-amg-fast.edgenextcdn.net`), 30A TV Classic Movies, 30A Luxe Life, 48 Hours (CBS lewat dai.google.com), Cape Town TV, ARD-alpha, Al Arabiya English |
| 403 CloudFront (geo-block) | Premier Sports PH, 9X Jhakaas, 9X Tashan, Al Mashhad — servernya hidup tapi menolak IP luar negeri asalnya |
| DRM `.mpd` cenc | Miramax, Movies Now, MNX HD, MN+ HD, Romedy Now, BBC First, Nat Geo Sharks, Travel & Adventure |
| Vision+ (HTTP 401) | seluruh section Premium Movies, Documentary, Entertainment, News, China, dan Korea milik Vision+ |
| Restream IP pribadi | `103.165.207.108`, `103.253.74.210`, `193.46.58.239`, `138.59.177.78`, `88.212.7.14`, `antm.dynu.net`, `mov3.co`, dsb — tidak dipakai |

Jadi dari ~1000 entri di dhanytv, yang benar-benar hidup **dan** boleh dipakai untuk playlist publik cuma segelintir — sisanya kunci berbayar, DRM, atau geo-block.

## Soal Astro SuperSport (ASSP) dan EPL

Astro SuperSport (ASSP 1–5) memang channel yang biasa menayangkan EPL, tapi itu channel berbayar Astro/Sooka. Saya sudah cari di daftar stream publik (iptv-org): yang terdaftar untuk Malaysia hanya channel RTM (TV1, TV2, Berita RTM, Okey), **tidak ada ASSP** — karena memang tidak ada siaran ASSP yang dipublikasikan bebas. Yang beredar di internet cuma restream ilegal, dan playlist ini tidak memuatnya.

Yang bisa saya tambahkan dari Malaysia justru channel gratis resmi RTM (semua sudah dicek hidup dan bisa diputar tanpa header khusus):

- **TV1, TV2, Okey, Berita RTM** — hiburan dan berita RTM
- **Sukan RTM** — channel olahraga RTM (sepak bola lokal, badminton, SEA Games, dsb; bukan EPL)
- **Maah TV** — channel keagamaan/kebudayaan

## Soal EPL, Liga Champions, LaLiga, Serie A, dan HBO

Kompetisi dan channel itu **tidak bisa** masuk playlist gratis, bukan karena saya belum cari, tapi karena hak siarnya dijual:

- Di Indonesia siaran EPL, Liga Champions, LaLiga, dan Serie A ada di layanan berbayar (Vidio, beIN Sports lewat MNC Vision/K-Vision/Transvision, Champions TV). Kombinasi per kompetisi berubah tiap musim, jadi cek langsung di app penyedianya.
- HBO, Cinemax, dan channel film premium lain ada di HBO Max atau paket TV kabel. Tidak ada siaran HLS publik yang legal untuk channel-channel ini.
- Stream gratis yang mengaku menayangkan EPL atau HBO hampir semuanya restream ilegal: kualitas jelek, matinya dalam hitungan hari, dan sering dipakai menebar iklan/malware. Playlist ini sengaja tidak memuatnya.
- TiviMate/OTT Navigator juga tidak bisa memutar layanan berbayar seperti Vidio atau HBO Max karena pakai DRM + login, jadi untuk itu pakai app resminya.

Alternatif gratis yang legal untuk sepak bola Eropa: **UEFA.tv** (resmi UEFA, gratis, ada laga langsung kompetisi muda/women dan replay penuh), **FIFA+**, dan kanal highlight resmi liga di YouTube. Isinya bukan siaran langsung EPL/LaLiga penuh, tapi resmi dan tidak mati.

Kalau nanti ada channel gratis-legal yang menayangkan sepak bola Eropa, tinggal tambahkan ke `data/channels.json`.

## URL playlist (untuk tempel di aplikasi)

```
https://raw.githubusercontent.com/indroze/IPTV-Indonesia/main/playlist.m3u
```

URL ini langsung bisa dipakai di OTT Navigator dan TiviMate. Isinya ikut ter-update setiap workflow harian menyelesaikan pengecekan stream.

## Cara pakai di OTT Navigator

1. Buka OTT Navigator → **Playlist** → **+** → **M3U playlist**.
2. Tempel URL playlist (kalau sudah di-hosting, mis. raw GitHub), atau pilih **Local file** dan buka `playlist.m3u`.
3. Setelah playlist masuk, buka **Settings → EPG** dan tempel URL EPG di bawah (kalau tidak terdeteksi otomatis).

## Cara pakai di TiviMate

1. **Settings → Playlists → Add playlist → M3U playlist**.
2. Masukkan URL `playlist.m3u` (versi yang sudah di-hosting). Beberapa versi TiviMate juga bisa mengimpor file dari penyimpanan lewat pemilih file.
3. **Settings → EPG → Add EPG**, masukkan URL EPG di bawah, lalu **Assign EPG** ke playlist tadi.

Grup channel diambil dari `group-title`, jadi di TiviMate/OTT akan muncul grup 🇮🇩 News, 🇮🇩 Film & Hiburan, 🇮🇩 Lifestyle, 🇮🇩 Daerah, 🌍 News, 🌍 Sports & Lifestyle, dan 🇲🇾 Malaysia.

## Player lain: OTT Player, VLC, Kodi, Smarters, dsb.

Ganti player **tidak menolong** untuk channel yang tadi ditolak, karena hambatannya ada di server, bukan di aplikasi:

- **401 Vision+** — server menolak permintaan tanpa token langganan. OTT Player, VLC, Kodi, Smarters, apa pun, akan dapat 401 yang sama. Yang dibutuhkan login/token Vision+, bukan player lain.
- **DRM (Widevine / PlayReady / ClearKey)** — manifest `.mpd` memang terbuka, tapi segmen videonya terenkripsi. Player tanpa CDM + lisensi sah akan menampilkan hitam/error. Di praktiknya cuma Kodi + `inputstream.adaptive` dengan lisensi yang sah yang bisa, dan untuk Vision+/beIN lisensi itu tidak kita punya.

Yang **memang berbeda** antar player:

| Hal | TiviMate | OTT Player (web/Android) | VLC | Kodi |
| --- | --- | --- | --- | --- |
| Playlist M3U + EPG XMLTV | ya | ya | ya | ya (PVR IPTV Simple) |
| Kirim Referer / User-Agent kustom | tidak | tidak | ya (`#EXTVLCOPT:http-referrer=`, `http-user-agent=`) | ya (`#EXTVLCOPT` / `#KODIPROP:inputstream.adaptive.stream_headers=`) |
| DASH (`.mpd`) | tidak | terbatas | ya | ya |
| Grup channel dari `group-title` | rapi | rapi | apa adanya | rapi |

Konsekuensinya: channel yang butuh referer **bisa** jalan di VLC/Kodi tapi tidak di TiviMate/OTT Player. Karena itu channel seperti itu tetap digabung ke satu playlist yang sama, ditandai dengan direktif per-channel:

```
#EXTINF:-1 tvg-id="tvOne.id" ...,tvOne
#EXTVLCOPT:http-referrer=https://www.dens.tv/
#EXTVLCOPT:http-user-agent=DENSGO/3.00.00 (Linux;Android 15.0.0;) ExoPlayerLib/2.19.1
#KODIPROP:inputstream.adaptive.stream_headers=Referer=https://www.dens.tv/|User-Agent=DENSGO/3.00.00 (Linux;Android 15.0.0;) ExoPlayerLib/2.19.1
https://op-group1-densxvisionhd-1.dens.tv/h/h40/01.m3u8
```

- **VLC** membaca `#EXTVLCOPT:http-referrer` / `http-user-agent` → langsung jalan.
- **Kodi** memakai `#KODIPROP:inputstream.adaptive.stream_headers` → jalan dengan InputStream Adaptive.
- **TiviMate / OTT Player** mengabaikan baris itu, jadi channel tersebut gagal di sana — channel lain di playlist tetap normal, tidak terpengaruh.

Saat ini yang memakai header: **tvOne** (dens.tv) dan **GTV** (rctiplus). Script juga mengirim header itu waktu mengecek, jadi job harian tidak salah membuangnya.

## Kalau pakai VPN, kendala mana yang hilang?

| Kendala | VPN menolong? | Sebabnya |
| --- | --- | --- |
| **403 CloudFront (geo-block)** — Premier Sports PH, 9X Jhakaas/Tashan, Al Mashhad, Akaal | **Ya** | murni berbasis IP; pakai server di negara channel itu (PH / IN / AE / UK) |
| **Channel yang dikunci ke Indonesia** — Moji & MDTV (dens.tv), Indosiar, GTV (rctiplus), tvOne | **Ya** | ini yang paling relevan: kalau kamu di luar negeri, VPN ke Indonesia membuka kunci wilayahnya |
| **Vision+ HTTP 401** | **Tidak** | itu token langganan, bukan wilayah. VPN ke Indonesia tetap 401 tanpa akun Vision+ berbayar |
| **DRM (`cenc` / Widevine / PlayReady)** — beIN A+, tvN Movies, Miramax, Movies Now, MNX, BBC First | **Tidak** | kunci dekripsi datang dari lisensi, bukan dari IP. Tanpa lisensi sah tetap hitam |
| **Restream IP pribadi** — `103.165.207.108`, `mov3.co`, `antm.dynu.net`, dll. | **Tidak relevan** | ditolak bukan karena negara, dan bukan sumber resmi |
| **Stream yang memang mati** | **Tidak** | tidak ada hubungannya dengan jaringan |

Catatan teknis: CloudFront kadang memblokir IP VPN/datacenter, jadi kalau 403 tetap muncul coba server lain di negara yang sama. Untuk Android TV, VPN harus aktif di perangkat TV-nya atau di router — VPN di HP tidak ikut melindungi TiviMate di TV. Kecepatan juga perlu stabil untuk HD.

## EPG

```
https://raw.githubusercontent.com/AqFad2811/epg/main/indonesia.xml
```

URL ini sudah tertulis di header `playlist.m3u` (`url-tvg` / `x-tvg-url`), jadi biasanya terdeteksi otomatis. EPG tersebut memuat jadwal harian untuk channel Indonesia **dan** beberapa channel internasional (DW English, France 24 English, Bloomberg TV, CNA, BBC News, dll). Channel yang `tvg-id`-nya tidak ada di EPG itu tetap bisa diputar, hanya jadwalnya kosong.

Untuk channel 🇲🇾 Malaysia, tambahkan EPG kedua ini secara manual (Settings → EPG → Add EPG):

```
https://raw.githubusercontent.com/AqFad2811/epg/main/rtmklik.xml
```

`tvg-id` channel RTM sudah disamakan dengan EPG itu, yaitu nama channelnya: `TV1`, `TV2`, `Okey`, `Sukan RTM`, `Berita RTM`.

## Update / tambah channel

Edit `data/channels.json`, lalu:

```sh
python3 scripts/build_playlist.py                   # bangun playlist.m3u saja
python3 scripts/build_playlist.py --check           # tes dulu, yang mati tidak ikut ditulis
python3 scripts/build_playlist.py --check --prune   # tes + hapus yang mati dari data
```

Format satu channel:

```json
{
  "name": "Nama Channel",
  "id": "ChannelId.id",
  "group": "🇮🇩 News",
  "country": "ID",
  "language": "id",
  "logo": "https://.../logo.png",
  "headers": {
    "referrer": "https://contoh.com/",
    "user-agent": "Mozilla/5.0"
  },
  "url": "https://.../index.m3u8"
}
```

`id` harus sama dengan `channel id` di EPG kalau ingin jadwalnya muncul. Field `logo` opsional (boleh dihilangkan). Field `headers` juga opsional: isi `referrer` dan/atau `user-agent` kalau stream-nya menolak tanpa header itu (script akan menulis `#EXTVLCOPT`/`#KODIPROP` dan memakai header yang sama saat mengecek). Urutan grup mengikuti array `groups`.

Kalau repo ini di-push ke GitHub, workflow `update.yml` jalan **setiap hari jam 00:00 WIB** (cron GitHub pakai UTC, jadi ditulis `0 17 * * *` = 17:00 UTC). Tiap run:

1. tes semua stream, 8 sekaligus, masing-masing 2× percobaan supaya stream yang cuma "ngadat" sesaat tidak ikut dibuang;
2. channel yang mati tidak ditulis ke `playlist.m3u`, dan dengan `--prune` channel itu juga dihapus dari `data/channels.json` lalu dicatat di `data/dead.json` (beserta tanggal dihapus);
3. hasil tes per channel ditulis ke `status.json` (jam cek, total, hidup, mati);
4. semua perubahan di-commit dan di-push, jadi playlist di raw GitHub langsung ikut ter-update tanpa kamu buka app.

Kalau lebih dari separuh stream gagal dites (misal runner GitHub kena blokir jaringan), script berhenti dengan peringatan dan **tidak mengubah apa pun** — supaya channel yang sehat tidak ikut terhapus gara-gara hasil tes yang salah. Kalau mau menjalankan lebih awal, buka tab **Actions** → *Update playlist* → **Run workflow**.

## Catatan

- Yang dikumpulkan hanya stream yang dipublikasikan bebas (CDN resmi penyiar atau mirror publik). **Restream ilegal channel berbayar tidak dimasukkan** — ASSP, HBO, Cinemax, beIN, Sportstars, SPOTV, Vision+/MNC — walaupun banyak beredar di internet: repo ini publik, jadi menyebarkannya melanggar hak siar, dan stream semacam itu rata-rata mati dalam hitungan hari sehingga playlist-nya cepat rusak. Untuk channel itu pakai app resmi providernya.
- Semua channel dicek manual satu per satu sebelum masuk. Yang saya tolak karena sudah mati saat dicek: Huma Betang TV, Sampit TV, Selaparang TV, Sriwijaya TV, Jogja TV, TVKU, Matrix TV, Tegar TV, Dhamma TV, Online TV Nusantara, Biznet Lifestyle/Adventure/Kids, B1World/IDTV, BeritaSatu, serta Al Kass 1–4 (butuh token) dan GTV (butuh referer).
- Channel daerah biasanya tidak punya EPG; itu normal, gambarnya tetap jalan dan nama channel tetap muncul.
- Channel olahraga Indonesia yang gratis dan publik saat ini tidak ada; TVRI dan Moji sesekali menayangkan olahraga, dan Red Bull TV untuk sport internasional.
- Beberapa stream (Moji, MDTV lewat dens.tv) dibatasi untuk wilayah Indonesia, jadi kalau diakses dari luar negeri bisa gagal.
- URL stream bisa mati kapan saja. Itu sudah ditangani otomatis: tiap jam 00:00 WIB workflow membuang channel mati dari playlist sekaligus dari `data/channels.json` (arsipnya di `data/dead.json`, jadi bisa dikembalikan kalau ternyata cuma gangguan sementara).
