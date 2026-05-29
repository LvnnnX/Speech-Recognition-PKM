import os
import argparse
from pathlib import Path
from tqdm import tqdm
# import speech_recognition as sr
import pyaudio
import wave
import glob
import librosa
import pandas as pd
import numpy as np
import pickle


CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
ROOT = os.getcwd()

all_type = ['maju','belok_kiri','belok_kanan','serong_kiri','serong_kanan','stop','putar_balik_kiri', 'putar_balik_kanan']

model = pickle.load(open(os.path.join('model','svm_model_speech_recognition.pkl'), 'rb'))

scaler = pickle.load(open(os.path.join('model','svm_scaler_speech_recognition.pkl'), 'rb'))

maps = {
    'm' : 0, #maju,
    'b' : 1, #belok_kiri,
    'k' : 2, #belok_kanan,
    's' : 3, #serong_kiri,
    'r' : 4, #serong_kanan,
    't' : 5, #stop,
    'p' : 6, #putar_balik_kiri,
    'l' : 7, #putar_balik_kanan,
    'o' : 8 #other
}

key_list = list(maps.keys())
val_list = list(maps.values())

def mfcc(audio_obj:str=None, frame_rate:int=2048, hop_len:int=512, mfcc_num:int=100):
    signal, sr = librosa.load(audio_obj)
    mfcc_spectrum = librosa.feature.mfcc(y=signal, sr=sr, n_fft=frame_rate, hop_length=hop_len, n_mfcc=mfcc_num)
    mfcc_features = np.mean(mfcc_spectrum, axis=1)
    return mfcc_features

def audio_features(path:os.PathLike=None, frame_size:int=2048, hop_len:int=512, mfcc_num:int=100):
    audios_mfcc = []

    mfcc_score = mfcc(audio_obj=path, frame_rate=frame_size, hop_len=hop_len, mfcc_num=mfcc_num)
    audios_mfcc.append(mfcc_score)

    audio_features = np.column_stack(audios_mfcc)
    df = pd.DataFrame(audio_features)
    df = df.T

    return df

def predict(num:int | None = None):
    if num is None:
        df = audio_features(path=os.path.join(ROOT, 'tmp', 'data.wav'))
    else:
        df = audio_features(path=os.path.join(ROOT, 'tmp', f'data_{num}.wav'))
    df = scaler.transform(df)
    y_pred = model.predict(df)
    return y_pred

def classify(num:int | None = None):
    """Return the predicted command key for the most recent recording.

    The SVM returns a class label directly. If a model ever returns
    per-class scores instead, collapse to the highest-scoring class.
    Avoids the old double-``predict()`` call (one inference per recording).
    """
    prediction = predict(num)[0]
    if hasattr(prediction, "tolist") and np.ndim(prediction) > 0:
        scores = prediction.tolist()
        prediction = scores.index(max(scores))
    return key_list[val_list.index(int(prediction))]

def record_clip(seconds:int = 3):
    """Record a mono WAV clip from the default mic into tmp/data.wav."""
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)
    print("Recording...")
    FRAMES = []
    for _ in range(0, int(RATE / CHUNK * seconds)):
        FRAMES.append(stream.read(CHUNK))

    stream.stop_stream()
    stream.close()
    p.terminate()

    wf = wave.open('data.wav', 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(FRAMES))
    wf.close()

def main():
    if not os.path.exists(os.path.join(ROOT, 'tmp')):
        os.mkdir(os.path.join(ROOT, 'tmp'))
    os.chdir(os.path.join(ROOT, 'tmp'))
    while True:
        record_clip(seconds=3)
        print(classify())

def check_microphone() -> None:
    print("Checking for microphone...")
    print(pyaudio.PyAudio().get_default_input_device_info())

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Speech-command recognition (MFCC + SVM).")
    parser.add_argument("--listen", action="store_true",
                        help="Continuously record and predict commands (Ctrl+C to stop)")
    args = parser.parse_args()
    check_microphone()
    if args.listen:
        try:
            main()
        except KeyboardInterrupt:
            print("\nStopped.")
