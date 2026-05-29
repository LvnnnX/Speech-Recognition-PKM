# Speech-Recognition-PKM

> Pengenalan perintah suara Bahasa Indonesia untuk mengontrol robot — dibuat untuk proyek PKM-KC.

[![Status](https://img.shields.io/badge/status-active-brightgreen)]()
[![License](https://img.shields.io/badge/license-GPLv3-blue)]()

Repo: [github.com/LvnnnX/Speech-Recognition-PKM](https://github.com/LvnnnX/Speech-Recognition-PKM)

---

## Tentang

Sistem ini merekam perintah suara singkat dalam Bahasa Indonesia (maju, belok
kiri, stop, dst.), mengklasifikasikannya dengan model MFCC + SVM, lalu
mengirim perintah gerak yang sesuai ke mikrokontroler (ESP32 / Arduino) lewat
serial. Dibuat sebagai bagian dari proyek PKM-KC (Karsa Cipta).

Repo juga memuat eksperimen terpisah **voice-to-voice** (suara Indonesia →
terjemahan → text-to-speech Korea) di folder [`voice-to-voice/`](voice-to-voice/).

## Fitur

- Klasifikasi 9 perintah gerak Bahasa Indonesia (8 arah + `other`/noise)
- Ekstraksi fitur audio MFCC (librosa) + klasifikasi SVM (scikit-learn)
- Generator dataset: rekam sampel berlabel langsung dari mikrofon
- Integrasi robot: kirim perintah ke ESP32 / Arduino via serial
- Eksperimen voice-to-voice: STT Indonesia → translate → TTS Korea

### Perintah

| key | command              | arti            |
| --- | -------------------- | --------------- |
| `m` | `maju`               | maju            |
| `b` | `belok_kiri`         | belok kiri      |
| `k` | `belok_kanan`        | belok kanan     |
| `s` | `serong_kiri`        | serong kiri     |
| `r` | `serong_kanan`       | serong kanan    |
| `t` | `stop`               | berhenti        |
| `p` | `putar_balik_kiri`   | putar balik kiri |
| `l` | `putar_balik_kanan`  | putar balik kanan |
| `o` | `other`              | noise / lainnya |

## Tech stack

| Layer | Tools |
| --- | --- |
| Audio I/O | PyAudio, wave, soundfile |
| Ekstraksi fitur | librosa (MFCC) |
| Model | scikit-learn (SVM + StandardScaler) |
| Link hardware | pyserial → ESP32 / Arduino |
| Eksperimen voice-to-voice | SpeechRecognition (Google STT), gTTS, OpenAI |

## Screenshot / Demo

<!-- Tambahkan confusion matrix / classification report dari model_maker.ipynb -->
<!-- ![Confusion matrix](docs/confusion_matrix.png) -->

Pipeline:

```text
mic ─► rekam 3s WAV (PyAudio)
        │
        ▼
   MFCC (librosa, 100 koef, mean-pooled)
        │
        ▼
   StandardScaler ─► SVM (scikit-learn)
        │
        ▼
   perintah ─► serial write ─► ESP32 / Arduino ─► motor
```

## Mulai cepat

Prasyarat: Python 3.10/3.11, mikrofon. Untuk kontrol robot: ESP32 / Arduino di
port serial (mis. `COM4`).

```bash
# clone
git clone https://github.com/LvnnnX/Speech-Recognition-PKM.git
cd Speech-Recognition-PKM

# install
pip install -r requirements.txt
```

> OS: dikembangkan di Windows (pakai `PyAudio` + `pywin32` + port serial gaya `COM4`).

## Konfigurasi & kredensial

Sebagian skrip butuh kredensial eksternal yang **tidak** ikut di repo. Buat
secara lokal:

| File | Dipakai oleh | Isi |
| --- | --- | --- |
| `token/api_token.json` | `openai_connector.py` | `{ "OpenAI_API": "your-key" }` |
| `api_secrets.py` | `paralelaudio.py` | `ASSEMBLYAI_API = "your-key"` |

> Kedua path sudah di-`.gitignore`. Jangan pernah commit key asli.

## Struktur folder

```text
Speech-Recognition-PKM/
├─ audio_dataset_generator.py   # rekam sampel perintah berlabel ke dataset/
├─ model_maker.ipynb            # ekstraksi MFCC + training SVM + evaluasi
├─ voice_recognition.py         # load SVM + scaler, prediksi dari mic
├─ serial_client.py             # serial reader threaded (integrasi robot)
├─ test-serial.py               # mic → prediksi → kirim perintah ke ESP32
├─ test-serial-paralel.py       # varian threaded
├─ paralelaudio.py              # STT realtime AssemblyAI (WIP)
├─ openai_connector.py          # helper OpenAI (SDK legacy)
├─ requirements.txt
├─ LICENSE                      # GPL-3.0
└─ voice-to-voice/              # eksperimen suara ID → TTS Korea
```

> Artefak hasil generate (`dataset/`, `model/`, `excel/`, `logs/`, `*.h5`,
> `tmp/`) tidak ikut di-commit — dibuat oleh skrip di bawah.

## Cara pakai

| Command | Fungsi |
| --- | --- |
| `python audio_dataset_generator.py` | rekam dataset (3 dtk/sampel ke `dataset/<perintah>/`) |
| `model_maker.ipynb` | ekstrak MFCC, latih SVM, simpan `.pkl` ke `model/` |
| `python voice_recognition.py` | cek mikrofon; panggil `main()` untuk loop prediksi |
| `python test-serial.py` | rekam → prediksi → tulis perintah via serial |

## Hardware

Hubungkan ESP32 / Arduino ke port serial dan sesuaikan port (mis. `COM4`) serta
baud rate di skrip serial. `test-serial.py` merekam suara, memprediksi
perintah, lalu mengirim key perintah ke board untuk menggerakkan motor.

## Roadmap

- [x] Rekam dataset suara
- [x] Latih model SVM (dilaporkan >80% akurasi)
- [ ] Latih model deep learning
- [ ] Tambah sampel noise/`other` untuk robustness
- [ ] Test end-to-end (mic → prediksi → serial)

## Kontribusi

PR welcome. Buka issue dulu buat perubahan besar.

## Catatan & caveat

- `serial_client.py` mengacu ke modul dari codebase robotik yang lebih besar
  (`lib.BrainDead_Models`, `src.state`, `config`) yang tidak disertakan di sini,
  jadi belum bisa jalan standalone.
- `voice_authentication.py` mengimpor modul `speaker_recognition` yang tidak ada
  — anggap sebagai sketch, bukan kode jalan.
- `openai_connector.py` masih pakai API legacy `openai.Completion` +
  `text-davinci-003` yang sudah deprecated.

## Lisensi

[GPL-3.0](LICENSE) © 2026 Pande Gede Dani Wismagatha
