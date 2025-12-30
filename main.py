from gtts import gTTS
import pygame
import time
import speech_recognition as sr
import os
import webbrowser
import datetime
import pyjokes
from openai import OpenAI
import yt_dlp

# Define your sites dict only for known/important sites (can still be used manually)
sites = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com"
}

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# === Tool functions ===
def get_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    return f"The time is {now}"

def tell_joke():
    return pyjokes.get_joke()

def open_site(site):
    # Try using the site dict first
    if site.lower() in sites:
        url = sites[site.lower()]
    else:
        # Otherwise search it directly
        url = f"https://www.google.com/search?q={site}"
    webbrowser.open(url)
    return f"Opening {site}"

import yt_dlp

def play_song_on_youtube(song):
    search_query = f"ytsearch1:{song}"  # '1' means get top result
    ydl_opts = {
        'quiet': True,
        'skip_download': True,
        'format': 'best',
        'extract_flat': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_query, download=False)
        if 'entries' in info and info['entries']:
            video_url = f"https://www.youtube.com/watch?v={info['entries'][0]['id']}"
            webbrowser.open(video_url)
            return f"Playing {song} on Youtube"
        else:
            return "Sorry, I couldn't find that song on YouTube."

# === Ask AI with function calling ===
def ask_ai(prompt):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are Jarvis, an AI assistant. You can call functions like get_time, tell_joke, open_site, or play_song_on_youtube based on user intent. Give short responses"},
            {"role": "user", "content": prompt}
        ],
        tools=[
            {"type": "function", "function": {"name": "get_time", "description": "Get the current time", "parameters": {}}},
            {"type": "function", "function": {"name": "tell_joke", "description": "Tell a random joke", "parameters": {}}},
            {
                "type": "function",
                "function": {
                    "name": "open_site",
                    "description": "Open any website, app, or page",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "site": {"type": "string", "description": "The name or topic of the website to open"}
                        },
                        "required": ["site"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "play_song_on_youtube",
                    "description": "Search and play a song or video on YouTube",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "song": {"type": "string", "description": "The name of the song or video to play"}
                        },
                        "required": ["song"]
                    }
                }
            }
        ],
        tool_choice="auto"
    )

    result = response.choices[0]

    if result.finish_reason == "tool_calls":
        tool_call = result.message.tool_calls[0]
        function_name = tool_call.function.name
        arguments = eval(tool_call.function.arguments)

        if function_name == "get_time":
            return get_time()
        elif function_name == "tell_joke":
            return tell_joke()
        elif function_name == "open_site":
            return open_site(arguments["site"])
        elif function_name == "play_song_on_youtube":
            return play_song_on_youtube(arguments["song"])
    else:
        return result.message.content

# === Speak function ===
def speak(text):
    tts = gTTS(text=text, lang='en')
    tts.save("temp.mp3")
    pygame.mixer.music.load("temp.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.5)
    pygame.mixer.music.stop()
    pygame.mixer.quit()
    os.remove("temp.mp3")
    pygame.mixer.init()

# === Main listening loop ===
pygame.init()
pygame.mixer.init()
listener = sr.Recognizer()

def listenInput():
    with sr.Microphone() as source:
        print("🎙️ Jarvis is listening...")
        voice = listener.listen(source)
        return voice

speak("Hello! I am your Jarvis assistant.")

while True:
    voiceInput = listenInput()
    try:
        command = listener.recognize_google(voiceInput).lower()
        print(f"👂 Heard: {command}")

        if "jarvis" in command:
            speak("Yes")
            voiceInput = listenInput()
            try:
                command = listener.recognize_google(voiceInput).lower()
                print(f"👉 Command: {command}")
                AiResponse = ask_ai(command)
                print(f"🤖 Response: {AiResponse}")
                speak(AiResponse)
            except sr.UnknownValueError:
                print("❌ I didn’t understand that.")
            except sr.RequestError:
                print("❌ Could not connect to Google speech.")
                speak("Sorry, speech service is unavailable.")
        else:
            print("🕶️ Trigger word 'Jarvis' not detected.")
    except sr.UnknownValueError:
        print("❌ Could not understand.")
    except sr.RequestError:
        print("❌ Google speech service error.")
        speak("Sorry, I can't connect to the speech service.")
    