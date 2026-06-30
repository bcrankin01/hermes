import subprocess
import yaml

config = yaml.safe_load(open("config.yaml"))

def transcribe(audio_path: str):
    result = subprocess.run(
        [config["whisper"]["binary"]], "-m", config["whisper"]["model"], "-f", audio_path, "-nt"],
        capture_output=True, text=True
    )
    return result.stdout.strip()
