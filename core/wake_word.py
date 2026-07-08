import pyaudio
import numpy as np
from openwakeword.model import Model

CHUNK = 1280
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
THRESHOLD = 0.5

def load_model():
    """
    Loads the hey_jarvis wake word model into memory.
    This only happens once at startup - keeps it fast during listening
    """
    print("Loading wake word model...")
    model = Model(wakeword_model_paths=["hey_jarvis"], inference_framework="onnx")
    print("Model loaded.")
    return model

def listen_for_wake_word(model, audio_stream):
    """
    Continously reads audio chunks from the mic and scores them.
    Returns True the moment the wake word is detected.
    This is a blocking function - it loops until it hears the trigger.
    """

    print("\nListening for 'Hey Jarvis'...")

    while True:
        # read raw bytes from the mic
        audio_bytes = audio_stream.read(CHUNK, exception_on_overflow=False)

        # Convert raw bytes to numpy array of ints
        # OpenWakeWord needs numbers, not bytes
        audio_np = np.frombuffer(audio_bytes, dtype=np.int16)

        scores = model.predict(audio_np)

        score = scores.get("hey_jarvis")

        if score > THRESHOLD:
            print(f"Wake word detected. (confidence: {score:.2f})")
            return True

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
            print("Awake. Waiting for question...")
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()

if __name__=="__main__":
    main()

    
