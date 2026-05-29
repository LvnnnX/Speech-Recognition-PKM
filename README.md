# Speech-Recognition-PKM

Voice-command recognition for controlling a robot in Indonesian, built for a
**PKM-KC** (Program Kreativitas Mahasiswa – Karsa Cipta) project. The system
records short spoken commands, classifies them with an MFCC + SVM model, and
sends the matching motion command to a microcontroller (ESP32 / Arduino) over
a serial link.

> The repo also contains a separate **voice-to-voice** experiment
> (Indonesian speech → translation → Korean text-to-speech) under
> [`voice-to-voice/`](voice-to-voice/).

---

## Commands

The classifier is trained on nine Indonesian motion commands:

| key | command              | meaning         |
| --- | -------------------- | --------------- |
| `m` | `maju`               | forward         |
| `b` | `belok_kiri`         | turn left       |
| `k` | `belok_kanan`        | turn right      |
| `s` | `serong_kiri`        | strafe left     |
| `r` | `serong_kanan`       | strafe right    |
| `t` | `stop`               | stop            |
| `p` | `putar_balik_kiri`   | U-turn left     |
| `l` | `putar_balik_kanan`  | U-turn right    |
| `o` | `other`              | noise / unknown |

---

## How It Works

```text
mic ─► record 3s WAV (PyAudio)
        │
        ▼
   MFCC features (librosa, 100 coeffs, mean-pooled)
        │
        ▼
   StandardScaler ─► SVM classifier (scikit-learn)
        │
        ▼
   predicted command ─► serial write ─► ESP32 / Arduino ─► motors
```

The model reportedly reaches **>80% accuracy** on the recorded dataset
(see [Roadmap](#roadmap)). A deep-learning variant (Keras/TensorFlow) was also
explored.

---

## Repository Structure

```text
Speech-Recognition-PKM/
├── audio_dataset_generator.py   # record labelled command samples to dataset/
├── audio_dataset_generator.ipynb
├── model_maker.ipynb            # MFCC extraction + SVM training + evaluation
├── voice_recognition.py         # load SVM + scaler, predict from the mic
├── voice_authentication.py      # speaker-ID sketch (see Notes)
├── serial_client.py             # threaded serial reader (robot integration)
├── test-serial.py               # mic → predict → send command to ESP32
├── test-serial-paralel.py       # threaded variant of the above
├── paralelaudio.py              # AssemblyAI realtime STT (WIP)
├── openai_connector.py          # OpenAI completion helper (legacy SDK)
├── rename_file.py               # dataset file housekeeping
├── requirements.txt
├── LICENSE                      # GPL-3.0
└── voice-to-voice/              # separate ID-speech → Korean-TTS experiment
    ├── main.py                  # Google STT → translate → Korean TTS
    ├── tts_kor.py               # gTTS Korean playback
    ├── openai_connector.py
    ├── mp3_to_wav_converter.py
    └── ...
```

> Generated artifacts (`dataset/`, `model/`, `excel/`, `logs/`, `*.h5`, `tmp/`)
> are **not** committed — they are produced by the scripts below.

---

## Requirements

- **OS**: Windows (uses `PyAudio` + `pywin32`; serial ports like `COM4`)
- **Python**: 3.10 / 3.11
- **Microphone** for recording and live inference
- **Microcontroller** (ESP32 / Arduino) on a serial port for robot control

```bash
git clone https://github.com/LvnnnX/Speech-Recognition-PKM
cd Speech-Recognition-PKM
pip install -r requirements.txt
```

> Some scripts need external credentials that are **not** in the repo:
> `openai_connector.py` reads `token/api_token.json` and `paralelaudio.py`
> imports `api_secrets.ASSEMBLYAI_API`. See [Configuration](#configuration).

---

## Usage

### 1. Record a dataset

Records 3-second clips per command into `dataset/<command>/`:

```bash
python audio_dataset_generator.py
```

It prompts before each command and counts down so you can get ready. Defaults
to 20 samples per command (50 for `other`).

### 2. Train the model

Open and run [`model_maker.ipynb`](model_maker.ipynb). It extracts MFCC
features, fits a `StandardScaler` + SVM, evaluates with a confusion matrix and
classification report, and saves:

```text
model/svm_model_speech_recognition.pkl
model/svm_scaler_speech_recognition.pkl
```

### 3. Predict from the microphone

```bash
python voice_recognition.py   # runs the mic check; call main() to loop predictions
```

### 4. Drive the robot

With an ESP32 / Arduino connected (adjust the port, e.g. `COM4`):

```bash
python test-serial.py
```

This records, predicts a command, and writes the command key over serial.

---

## Configuration

Credentials are intentionally kept out of version control. Create them locally:

`token/api_token.json` (for `openai_connector.py`):

```json
{ "OpenAI_API": "your-openai-key" }
```

`api_secrets.py` (for `paralelaudio.py`):

```python
ASSEMBLYAI_API = "your-assemblyai-key"
```

> Both paths are git-ignored. Never commit real keys.

---

## Roadmap

- [x] Record voice dataset
- [x] Train SVM model (reported >80% accuracy)
- [ ] Train a deep-learning model
- [ ] Add more noise/`other` samples for robustness
- [ ] End-to-end tests (mic → prediction → serial)

---

## Notes & Caveats

- The play loop and serial code target a **Windows + ESP32** setup; ports and
  device names are hard-coded in a few scripts and may need editing.
- `serial_client.py` references modules from a larger robotics codebase
  (`lib.BrainDead_Models`, `src.state`, `config`) that are **not** included
  here, so it won't run standalone in this repo.
- `voice_authentication.py` imports a `speaker_recognition` module that is not
  present — treat it as a sketch, not working code.
- `openai_connector.py` uses the legacy `openai.Completion` API with
  `text-davinci-003`, which is deprecated.

---

## License

Released under the [GNU GPL v3.0](LICENSE).
