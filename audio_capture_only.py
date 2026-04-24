# When ready, run in terminal: python stereo_acquisition/audio_capture_only.py

import os
from pathlib import Path
from datetime import datetime

import numpy as np
import sounddevice as sd
import soundfile as sf

# =========================
# USER SETTINGS
# =========================
SAMPLERATE = 48000
CHANNELS = 1          # try 2 first; if your capture dongle is mono, change to 1
DTYPE = "float32"
BLOCKSIZE = 1024
DEFAULT_SAVE_DIR = "audio_acq"

# =========================
# HELPERS
# =========================
def print_devices():
    print("\nAvailable audio devices:\n")
    devices = sd.query_devices()
    for i, dev in enumerate(devices):
        max_in = dev["max_input_channels"]
        max_out = dev["max_output_channels"]
        print(f"[{i}] {dev['name']} | inputs={max_in} outputs={max_out}")
    print()


def safe_experiment_name():
    name = input("Enter experiment name (or press Enter to use timestamp): ").strip()
    if not name:
        name = datetime.now().strftime("%H_%M_%S")
    return "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in name)


def make_output_path():
    script_dir = Path(__file__).resolve().parent
    save_root_input = input(
        f"Enter save folder name inside current directory "
        f"(or press Enter for '{DEFAULT_SAVE_DIR}'): "
    ).strip()
    save_root = save_root_input or DEFAULT_SAVE_DIR

    dated_dir = script_dir / save_root / datetime.now().strftime("%m_%d_%Y")
    dated_dir.mkdir(parents=True, exist_ok=True)

    exp_name = safe_experiment_name()
    output_path = dated_dir / f"{exp_name}.wav"

    index = 1
    while output_path.exists():
        output_path = dated_dir / f"{exp_name}_{index}.wav"
        index += 1

    return output_path


def choose_input_device():
    print_devices()

    raw = input("Enter input device index: ").strip()
    if raw == "":
        raise ValueError("You need to enter a valid input device index.")

    device_index = int(raw)
    dev = sd.query_devices(device_index)

    if dev["max_input_channels"] < 1:
        raise ValueError(f"Device {device_index} is not an input device.")

    print(f"\nSelected device: [{device_index}] {dev['name']}")
    return device_index, dev


def rms_meter(indata):
    rms = np.sqrt(np.mean(indata ** 2))
    meter = min(int(rms * 120), 50)
    bar = "#" * meter + "-" * (50 - meter)
    print(f"\rLevel: [{bar}]", end="", flush=True)


# =========================
# MAIN RECORDING FUNCTION
# =========================
def record_audio_only():
    output_path = make_output_path()
    device_index, dev = choose_input_device()

    usable_channels = min(CHANNELS, int(dev["max_input_channels"]))
    if usable_channels < CHANNELS:
        print(
            f"\nRequested {CHANNELS} channels, but device only supports "
            f"{dev['max_input_channels']}. Using {usable_channels} channel(s)."
        )

    print(f"\nSaving to: {output_path}")
    print("Recording started. Press Ctrl+C to stop.\n")

    audio_file = sf.SoundFile(
        str(output_path),
        mode="w",
        samplerate=SAMPLERATE,
        channels=usable_channels,
        subtype="PCM_16",
    )

    def callback(indata, frames, time, status):
        if status:
            print(f"\nAudio status: {status}")
        audio_file.write(indata)
        rms_meter(indata)

    try:
        with sd.InputStream(
            device=device_index,
            samplerate=SAMPLERATE,
            channels=usable_channels,
            dtype=DTYPE,
            blocksize=BLOCKSIZE,
            callback=callback,
        ):
            while True:
                sd.sleep(200)

    except KeyboardInterrupt:
        print("\n\nRecording stopped by user.")

    finally:
        audio_file.close()
        print(f"File saved: {output_path}")


if __name__ == "__main__":
    try:
        record_audio_only()
    except Exception as e:
        print(f"\nError: {e}")
