# When ready, run in terminal: python stereo_acquisition/audio_capture_only_v2.py

# Run the device finder
import sounddevice as sd  
for i, dev in enumerate(sd.query_devices()):  
    if dev['max_input_channels'] > 0:  
        print(f"[{i}] {dev['name']}")  

# Look for something like:
# [0] MacBook Pro Microphone  
# [1] USB Video Capture Audio (THIS ONE)  

import sounddevice as sd  
import soundfile as sf  
from datetime import datetime

# First, find your HDMI capture device  
print("Available audio input devices:")  
for i, dev in enumerate(sd.query_devices()):  
    if dev['max_input_channels'] > 0:  
        print(f"  [{i}] {dev['name']} ({dev['max_input_channels']} ch)")


# Set this to your HDMI capture card's audio device index  
DEVICE_INDEX = int(input("Enter device index for HDMI audio: "))

# Recording settings  
SAMPLERATE = 48000  
CHANNELS = 2  # HDMI audio is typically stereo

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')  
filename = f"dv5_audio_{timestamp}.wav"

print(f"Recording to {filename}... Press Ctrl+C to stop.")

try:  
    with sf.SoundFile(filename, mode='w', samplerate=SAMPLERATE,   
                       channels=CHANNELS) as f:  
        def callback(indata, frames, time, status):  
            if status:  
                print(f"Warning: {status}")  
            f.write(indata)  
          
        with sd.InputStream(device=DEVICE_INDEX, samplerate=SAMPLERATE,  
                           channels=CHANNELS, callback=callback):  
            while True:  
                sd.sleep(1000)  
except KeyboardInterrupt:  
    print(f"\nRecording saved: {filename}")  