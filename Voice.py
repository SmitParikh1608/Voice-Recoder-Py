'''import required libraries
import sounddevice as sd
from scipy.io.wavfile import write
import wavio as wv

# Sampling frequency
freq = 44100

# Recording duration
duration = 20

# Start recorder with the given values 
# of duration and sample frequency
recording = sd.rec(int(duration * freq), 
                   samplerate=freq, channels=2)

# Record audio for the given number of seconds
sd.wait()

# This will convert the NumPy array to an audio
# file with the given sampling frequency
write("recording0.wav", freq, recording)

# Convert the NumPy array to audio file
wv.write("recording1.wav", recording, freq, sampwidth=2)'''

'''import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import wavio as wv
import time

def beep():
    fs = 44100
    duration = 0.2
    t = np.linspace(0, duration, int(fs * duration), False)
    tone = 0.5 * np.sin(2 * np.pi * 1000 * t)
    sd.play(tone, fs)
    sd.wait()

freq = 44100
duration = 5

print("Recording starts in 3...")
time.sleep(1)
print("2...")
time.sleep(1)
print("1...")
time.sleep(1)

beep()
print("🔴 Recording started")

recording = sd.rec(int(duration * freq),
                   samplerate=freq, channels=2)

sd.wait()

print("⏹️ Recording finished")

write("recording0.wav", freq, recording)
wv.write("recording1.wav", recording, freq, sampwidth=2)'''

'''import sounddevice as sd
import numpy as np
import wave
import threading
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

fs = 44100
recording = []
is_recording = False
is_paused = False

def start_recording():
    global is_recording, recording
    is_recording = True
    recording = []
    threading.Thread(target=record).start()
    status_label.config(text="🔴 Recording...")

def record():
    global recording
    while is_recording:
        if not is_paused:
            data = sd.rec(int(0.5 * fs), samplerate=fs, channels=1)
            sd.wait()
            recording.append(data)

def pause_recording():
    global is_paused
    is_paused = True
    status_label.config(text="⏸️ Paused")

def resume_recording():
    global is_paused
    is_paused = False
    status_label.config(text="🔴 Recording...")

def stop_recording():
    global is_recording
    is_recording = False
    status_label.config(text="⏹️ Stopped")

def save_recording():
    if not recording:
        messagebox.showwarning("Warning", "No recording found!")
        return

    audio = np.concatenate(recording, axis=0)
    filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S.wav")

    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(fs)
        wf.writeframes((audio * 32767).astype(np.int16))

    messagebox.showinfo("Saved", f"File saved as {filename}")

def play_recording():
    if not recording:
        messagebox.showwarning("Warning", "No recording to play!")
        return

    audio = np.concatenate(recording, axis=0)
    sd.play(audio, fs)

# GUI
root = tk.Tk()
root.title("Smart Voice Recorder")
root.geometry("400x300")

status_label = tk.Label(root, text="Ready", font=("Arial", 14))
status_label.pack(pady=10)

tk.Button(root, text="Start", command=start_recording).pack(pady=5)
tk.Button(root, text="Pause", command=pause_recording).pack(pady=5)
tk.Button(root, text="Resume", command=resume_recording).pack(pady=5)
tk.Button(root, text="Stop", command=stop_recording).pack(pady=5)
tk.Button(root, text="Save", command=save_recording).pack(pady=5)
tk.Button(root, text="Play", command=play_recording).pack(pady=5)

root.mainloop()'''

import sounddevice as sd
import numpy as np
import wave
import threading
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from typing import Any, cast
import speech_recognition as sr
import pyttsx3
import os
import webbrowser

# Audio settings
fs = 44100
recording = []
is_recording = False
is_paused = False

# Voice engine
engine = None

def init_engine():
    global engine, voices
    if engine is None:
        engine = pyttsx3.init()
        voices = cast(list, engine.getProperty('voices'))
        engine.setProperty('voice', voices[0].id)
        engine.setProperty('rate', 150)

voices = []

def speak(text):
    def run():
        global engine
        init_engine()
        if engine is not None:
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()
# ---------------- RECORDING ---------------- #

def start_recording():
    global is_recording, recording
    is_recording = True
    recording = []
    threading.Thread(target=record).start()
    status_label.config(text="🔴 Recording...")

def record():
    global recording
    while is_recording:
        if not is_paused:
            data = sd.rec(int(0.5 * fs), samplerate=fs, channels=1)
            sd.wait()
            recording.append(data)

def pause_recording():
    global is_paused
    is_paused = True
    status_label.config(text="⏸️ Paused")

def resume_recording():
    global is_paused
    is_paused = False
    status_label.config(text="🔴 Recording...")

def stop_recording():
    global is_recording
    is_recording = False
    status_label.config(text="⏹️ Stopped")

def save_recording():
    if not recording:
        messagebox.showwarning("Warning", "No recording found!")
        return

    audio = np.concatenate(recording, axis=0)
    filename = datetime.now().strftime("recording_%Y%m%d_%H%M%S.wav")

    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(fs)
        wf.writeframes((audio * 32767).astype(np.int16))

    messagebox.showinfo("Saved", f"Saved as {filename}")

def play_recording():
    if not recording:
        messagebox.showwarning("Warning", "No recording!")
        return

    audio = np.concatenate(recording, axis=0)
    sd.play(audio, fs)

# ---------------- VOICE ASSISTANT ---------------- #

'''def listen_command():
    r: Any = sr.Recognizer()
    with sr.Microphone() as source:
        status_label.config(text="🎤 Listening...")
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)'''

def listen_command():
    global is_recording

    is_recording = False  # stop recorder safely
    start_wave()
    animate_listening()
    speak("Listening")

    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source, timeout=5, phrase_time_limit=5)

        command = r.recognize_google(audio).lower()  # type: ignore

        status_label.config(text=f"🧠 {command}")
        respond(command)

    except sr.WaitTimeoutError:
        status_label.config(text="⌛ Timeout")

    except sr.UnknownValueError:
        status_label.config(text="❌ Could not understand")

    except sr.RequestError:
        status_label.config(text="🌐 Network error")

    finally:
        stop_wave()
        stop_listening_animation()


def respond(command):
    if "time" in command:
        time_now = datetime.now().strftime("%H:%M")
        speak(f"The time is {time_now}")

    elif "date" in command:
        date_now = datetime.now().strftime("%d %B %Y")
        speak(f"Today's date is {date_now}")

    elif "open notepad" in command:
        speak("Opening Notepad")
        os.system("notepad")

    elif "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "hello" in command:
        speak("Hello! How can I help you?")

    elif "your name" in command:
        speak("I am your voice assistant")

    else:
        speak("Sorry, I don't understand")

        

BG_COLOR = "#0f172a"
TEXT = "#e2e8f0"
ACCENT = "#38bdf8"

# ---------------- GUI ---------------- #
root = tk.Tk()
root.title("Jarvis Voice Assistant")
root.geometry("400x550")
root.configure(bg=BG_COLOR)
root.resizable(False, False)

# Status Label
status_label = tk.Label(
    root,
    text="Ready",
    font=("Segoe UI", 16, "bold"),
    fg=TEXT,
    bg=BG_COLOR
)
status_label.pack(pady=15)

# ---------------- CANVAS (WAVE) ---------------- #
canvas = tk.Canvas(root, width=250, height=250, bg=BG_COLOR, highlightthickness=0)
canvas.pack()

center_x, center_y = 125, 125
base_radius = 30
circles = []

def create_circles():
    global circles
    circles.clear()

    for i in range(4):
        circle = canvas.create_oval(
            center_x - base_radius,
            center_y - base_radius,
            center_x + base_radius,
            center_y + base_radius,
            outline=ACCENT,
            width=2
        )
        circles.append(circle)

    canvas.create_text(center_x, center_y, text="🎤", font=("Arial", 28), fill=TEXT)

create_circles()

# ---------------- WAVE ANIMATION ---------------- #
is_wave_active = False

import math

wave_phase = 0

def animate_wave():
    global wave_phase

    if not is_wave_active:
        return

    wave_phase += 0.2

    for i, circle in enumerate(circles):
        dynamic = base_radius + (i * 15) + (10 * math.sin(wave_phase + i))

        canvas.coords(
            circle,
            center_x - dynamic,
            center_y - dynamic,
            center_x + dynamic,
            center_y + dynamic
        )

    root.after(50, animate_wave)


def start_wave():
    global is_wave_active
    is_wave_active = True
    animate_wave()

def stop_wave():
    global is_wave_active
    is_wave_active = False
    create_circles()

# ---------------- MIC BUTTON ---------------- #
mic_btn = tk.Button(
    root,
    text="🎤 Speak",
    font=("Segoe UI", 13, "bold"),
    bg="#38bdf8",
    fg="black",
    command=lambda: threading.Thread(target=listen_command, daemon=True).start(),
    relief="flat",
    width=18
)
mic_btn.pack(pady=20)

# ---------------- LISTEN ANIMATION ---------------- #
is_listening_anim = False

def animate_listening():
    global is_listening_anim

    if is_listening_anim:
        return

    is_listening_anim = True
    dots = ["", ".", "..", "..."]

    def loop(i=0):
        if not is_listening_anim:
            return
        status_label.config(text="🎤 Listening" + dots[i % 4])
        root.after(400, loop, i+1)

    loop()

def stop_listening_animation():
    global is_listening_anim
    is_listening_anim = False


# ---------------- BUTTONS ---------------- #
def create_button(text, cmd):
    return tk.Button(
        root,
        text=text,
        command=cmd,
        font=("Segoe UI", 10),
        bg="#1e293b",
        fg=TEXT,
        relief="flat",
        width=20
    )

create_button("Start Recording", start_recording).pack(pady=3)
create_button("Pause", pause_recording).pack(pady=3)
create_button("Resume", resume_recording).pack(pady=3)
create_button("Stop", stop_recording).pack(pady=3)
create_button("Save", save_recording).pack(pady=3)
create_button("Play", play_recording).pack(pady=3)

# Recorder Buttons
tk.Button(root, text="Start Recording", command=start_recording).pack(pady=5)
tk.Button(root, text="Pause", command=pause_recording).pack(pady=5)
tk.Button(root, text="Resume", command=resume_recording).pack(pady=5)
tk.Button(root, text="Stop", command=stop_recording).pack(pady=5)
tk.Button(root, text="Save", command=save_recording).pack(pady=5)
tk.Button(root, text="Play", command=play_recording).pack(pady=5)

# Assistant Button
tk.Button(root, text="🎤 Voice Command", command=listen_command).pack(pady=15)

print("GUI starting...")

root.mainloop()
