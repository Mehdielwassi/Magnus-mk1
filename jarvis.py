import tkinter as tk
import pyttsx3
import speech_recognition as sr
import os
import datetime
import webbrowser
import requests
import random
import threading
import time
import re

OPENWEATHER_API_KEY = "42eaa73f3edd4121a1d111110252207"  # <-- Replace with your OpenWeatherMap API key

# Voice settings - you can change this
VOICE_INDEX = 1  # 0 = first voice (usually male), 1 = second voice (usually female)

def list_available_voices():
    """List all available voices on the system"""
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    print("\n=== Available Voices ===")
    for i, voice in enumerate(voices):
        print(f"Voice {i}: {voice.name}")
    engine.stop()
    return voices

def change_voice_command(command):
    """Handle voice change commands"""
    global VOICE_INDEX
    if "change voice to male" in command or "use male voice" in command:
        VOICE_INDEX = 0
        speak("Voice changed to male.")
    elif "change voice to female" in command or "use female voice" in command:
        VOICE_INDEX = 1
        speak("Voice changed to female.")
    elif "list voices" in command or "show voices" in command:
        voices = list_available_voices()
        speak(f"I found {len(voices)} voices. Check the console for details.")
    elif "change voice to" in command:
        match = re.search(r"change voice to (\d+)", command)
        if match:
            voice_num = int(match.group(1))
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if 0 <= voice_num < len(voices):
                VOICE_INDEX = voice_num
                speak(f"Voice changed to voice {voice_num}.")
            else:
                speak(f"Sorry, voice {voice_num} is not available.")
            engine.stop()

jokes = [
    "Why did the computer show up at work late? It had a hard drive!",
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the developer go broke? Because he used up all his cache!",
    "Why was the JavaScript developer sad? Because he didn't 'null' his feelings!",
    "Why did the robot go on vacation? To recharge his batteries!"
]

def get_weather(city):
    WEATHERAPI_KEY = OPENWEATHER_API_KEY
    url = f"http://api.weatherapi.com/v1/current.json?key={WEATHERAPI_KEY}&q={city}"
    try:
        response = requests.get(url)
        data = response.json()
        if "error" in data:
            return f"Sorry, I couldn't find the weather for {city}."
        condition = data["current"]["condition"]["text"]
        temp = data["current"]["temp_c"]
        return f"The weather in {city} is {condition} with a temperature of {temp}°C."
    except Exception as e:
        return "Sorry, I couldn't get the weather information."

def set_reminder(seconds, message="Time's up!"):
    def remind():
        time.sleep(seconds)
        speak(message)
    threading.Thread(target=remind, daemon=True).start()

def launch_app(app_name):
    """Launch applications by name"""
    # Common app mappings - add more as needed
    apps = {
        'notepad': 'notepad.exe',
        'calculator': 'calc.exe',
        'paint': 'mspaint.exe',
        'discord': 'Discord.exe',
        'spotify': 'Spotify.exe',
        'chrome': 'chrome.exe',
        'firefox': 'firefox.exe',
        'edge': 'msedge.exe',
        'visual studio code': 'Code.exe',
        'vscode': 'Code.exe',
        'vs code': 'Code.exe',
        'word': 'WINWORD.EXE',
        'excel': 'EXCEL.EXE',
        'powerpoint': 'POWERPNT.EXE',
        'steam': 'steam.exe',
        'vlc': 'vlc.exe',
        'photoshop': 'Photoshop.exe',
        'obs': 'obs64.exe',
        'teams': 'Teams.exe',
        'zoom': 'Zoom.exe',
        'whatsapp': 'WhatsApp.exe'
    }
    
    app_name_lower = app_name.lower()
    
    # Try direct mapping first
    if app_name_lower in apps:
        try:
            os.system(f'start {apps[app_name_lower]}')
            return True
        except:
            pass
    
    # Try partial matches
    for key, exe in apps.items():
        if app_name_lower in key or key in app_name_lower:
            try:
                os.system(f'start {exe}')
                return True
            except:
                pass
    
    return False

def smart_find_and_open(name):
    search_dirs = [
        os.getcwd(),
        os.path.expanduser(r"~\Desktop"),
        os.path.expanduser(r"~\Documents"),
        os.path.expanduser(r"~\Downloads"),
        os.path.expanduser(r"~\Pictures")
    ]
    name_lower = name.lower()
    # First, try exact match
    for directory in search_dirs:
        if not os.path.exists(directory):
            continue
        for item in os.listdir(directory):
            if item.lower() == name_lower:
                full_path = os.path.join(directory, item)
                if os.path.isfile(full_path):
                    speak(f"Opening {item}.")
                    os.startfile(full_path)
                    return True
                elif os.path.isdir(full_path):
                    speak(f"Opening folder {item}.")
                    os.startfile(full_path)
                    return True
    # If no exact match, try partial match
    for directory in search_dirs:
        if not os.path.exists(directory):
            continue
        for item in os.listdir(directory):
            if name_lower in item.lower():
                full_path = os.path.join(directory, item)
                if os.path.isfile(full_path):
                    speak(f"Opening {item}.")
                    os.startfile(full_path)
                    return True
                elif os.path.isdir(full_path):
                    speak(f"Opening folder {item}.")
                    os.startfile(full_path)
                    return True
    return False

def handle_command(command):
    # Voice commands first
    if any(phrase in command for phrase in ["change voice", "use male voice", "use female voice", "list voices", "show voices"]):
        change_voice_command(command)
        return
    
    if "time" in command:
        now = datetime.datetime.now().strftime("%H:%M")
        speak(f"The time is {now}")
    elif "weather in" in command or "what's the weather in" in command:
        match = re.search(r"weather in ([a-zA-Z ]+)", command)
        if not match:
            match = re.search(r"what's the weather in ([a-zA-Z ]+)", command)
        if match:
            city = match.group(1).strip()
            weather_report = get_weather(city)
            speak(weather_report)
        else:
            speak("Please specify a city for the weather.")
    elif "tell me a joke" in command or "joke" in command:
        joke = random.choice(jokes)
        speak(joke)
    elif "remind me in" in command:
        match = re.search(r"remind me in (\d+) (second|seconds|minute|minutes)", command)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)
            seconds = amount * 60 if "minute" in unit else amount
            speak(f"Okay, I will remind you in {amount} {unit}.")
            set_reminder(seconds)
        else:
            speak("Sorry, I couldn't understand the reminder time.")
    elif "set an alarm at" in command:
        match = re.search(r"set an alarm at (\d{1,2}) ?(am|pm)", command)
        if match:
            hour = int(match.group(1))
            period = match.group(2)
            now = datetime.datetime.now()
            alarm_hour = hour if period == "am" else (hour + 12 if hour != 12 else 12)
            alarm_time = now.replace(hour=alarm_hour, minute=0, second=0, microsecond=0)
            if alarm_time < now:
                alarm_time += datetime.timedelta(days=1)
            seconds = (alarm_time - now).total_seconds()
            speak(f"Alarm set for {hour} {period.upper()}.")
            set_reminder(seconds, message="Alarm! It's time.")
        else:
            speak("Sorry, I couldn't understand the alarm time.")
    elif "open google" in command:
        speak("Opening Google.")
        webbrowser.open("https://www.google.com")
    elif "open youtube" in command:
        speak("Opening YouTube.")
        webbrowser.open("https://www.youtube.com")
    elif "open instagram" in command:
        speak("Opening Instagram.")
        webbrowser.open("https://www.instagram.com")
    elif "launch" in command or "open" in command:
        # Handle app launches
        app_patterns = [
            r"launch (.+)",
            r"open (.+)",
            r"start (.+)"
        ]
        
        for pattern in app_patterns:
            match = re.search(pattern, command)
            if match:
                app_name = match.group(1).strip()
                
                # Skip if it's a folder/file command we already handle
                if app_name in ["google", "youtube", "instagram", "my documents", "downloads", "pictures"]:
                    break
                
                # Try to launch as app first
                if launch_app(app_name):
                    speak(f"Launching {app_name}.")
                    return
                
                # If app launch failed, try file/folder search
                if app_name.startswith("open "):
                    app_name = app_name[5:].strip()
                
                if os.path.isfile(app_name):
                    speak(f"Opening {app_name}.")
                    os.startfile(app_name)
                    return
                elif os.path.isdir(app_name):
                    speak(f"Opening folder {app_name}.")
                    os.startfile(app_name)
                    return
                elif smart_find_and_open(app_name):
                    return
                else:
                    speak(f"Sorry, I couldn't find or launch {app_name}.")
                    return
        
        # If no pattern matched, continue with other commands
    elif "open my documents" in command:
        path = os.path.expanduser(r"~\Documents")
        if os.path.exists(path):
            speak("Opening Documents folder.")
            os.startfile(path)
        else:
            speak("Documents folder not found.")
    elif "open downloads" in command:
        path = os.path.expanduser(r"~\Downloads")
        if os.path.exists(path):
            speak("Opening Downloads folder.")
            os.startfile(path)
        else:
            speak("Downloads folder not found.")
    elif "open pictures" in command:
        path = os.path.expanduser(r"~\Pictures")
        if os.path.exists(path):
            speak("Opening Pictures folder.")
            os.startfile(path)
        else:
            speak("Pictures folder not found.")
    elif command.startswith("open "):
        filename = command[5:].strip()
        if os.path.isfile(filename):
            speak(f"Opening {filename}.")
            os.startfile(filename)
        elif os.path.isdir(filename):
            speak(f"Opening folder {filename}.")
            os.startfile(filename)
        elif smart_find_and_open(filename):
            pass
        else:
            speak(f"Sorry, I couldn't find {filename} in your folders.")
    elif "exit" in command or "shutdown" in command:
        speak("Goodbye.")
        root.destroy()
    else:
        speak("Sorry, I don’t know that command.")

def process_text_input(event=None):
    command = entry.get().lower()
    entry.delete(0, tk.END)
    handle_command(command)

def listen_and_process():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        speak("I'm listening...")
        audio = r.listen(source)
    try:
        command = r.recognize_google(audio).lower()
        entry.delete(0, tk.END)
        entry.insert(0, command)
        handle_command(command)
    except:
        speak("Sorry, I didn't catch that.")

def speak(text):
    print(f"JARVIS: {text}")
    response_var.set(text)
    engine = pyttsx3.init()
    
    # Get available voices and set the selected one
    voices = engine.getProperty('voices')
    if voices and len(voices) > VOICE_INDEX:
        engine.setProperty('voice', voices[VOICE_INDEX].id)
    
    engine.setProperty('rate', 150)  # Speed (50-300, default ~200)
    engine.setProperty('volume', 0.9)  # Volume (0.0-1.0)
    engine.say(text)
    engine.runAndWait()

# === GUI ===
root = tk.Tk()
root.title("MAGNUS Assistant")
root.geometry("440x320")
root.configure(bg="#181c20")

accent = "#00aaff"
font_main = ("Segoe UI", 14)
font_title = ("Segoe UI", 20, "bold")
font_btn = ("Segoe UI", 13, "bold")

logo = tk.Label(root, text="🤖", font=("Segoe UI Emoji", 32), bg="#181c20", fg=accent)
logo.pack(pady=(18, 0))
title = tk.Label(root, text="MAGNUS Assistant", font=font_title, fg="white", bg="#181c20")
title.pack(pady=(0, 10))

entry = tk.Entry(root, font=font_main, width=32, bg="#23272e", fg="white", insertbackground=accent, relief="flat")
entry.pack(pady=8)
entry.bind("<Return>", process_text_input)

response_var = tk.StringVar()
response_label = tk.Label(root, textvariable=response_var, font=("Segoe UI", 12), fg=accent, bg="#181c20", wraplength=400, justify="center")
response_label.pack(pady=(0, 10))

btn_frame = tk.Frame(root, bg="#181c20")
btn_frame.pack(pady=8)

btn_listen = tk.Button(
    btn_frame, text="🎤 Speak", font=font_btn, bg=accent, fg="white", relief="flat", width=12, height=2, bd=0,
    activebackground="#0088cc", activeforeground="white", command=listen_and_process
)
btn_listen.grid(row=0, column=0, padx=8)

btn_exit = tk.Button(
    btn_frame, text="❌ Exit", font=font_btn, bg="#ff4d4d", fg="white", relief="flat", width=12, height=2, bd=0,
    activebackground="#cc2222", activeforeground="white", command=root.quit
)
btn_exit.grid(row=0, column=1, padx=8)

root.mainloop()
