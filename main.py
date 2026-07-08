import tempfile
import wave

import pyaudio

from core.assistant import ask
from core.stt import transcribe
from core.wake_word import CHANNELS, CHUNK, FORMAT, RATE, listen_for_wake_word, load_model

RECORD_SECONDS = 5


def record_audio(stream, p, path):
    frames = [stream.read(CHUNK, exception_on_overflow=False) for _ in range(int(RATE / CHUNK * RECORD_SECONDS))]

    with wave.open(path, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b"".join(frames))


def main():
    p = pyaudio.PyAudio()

    stream = p.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK
    )

    model = load_model()

    try:
        while True:
            listen_for_wake_word(model, stream)
            print("Awake. Listening for your question...")

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                record_audio(stream, p, tmp.name)
                text = transcribe(tmp.name)

            print(f"You said: {text}")

            reply = ask(text)
            print(f"Hermes: {reply}")
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()


if __name__ == "__main__":
    main()
