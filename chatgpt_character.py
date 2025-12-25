import time
import keyboard
from rich import print
from azure_speech_to_text import SpeechToTextManager
from openai_chat import OpenAiManager
from eleven_labs import ElevenLabsManager
from audio_player import AudioManager

ELEVENLABS_VOICE = "2DBqnq272FrZrzXWt1O8"  # Your ElevenLabs voice
BACKUP_FILE = "ChatHistoryBackup.txt"

elevenlabs_manager = ElevenLabsManager()
speechtotext_manager = SpeechToTextManager()
openai_manager = OpenAiManager()
audio_manager = AudioManager()

FIRST_SYSTEM_MESSAGE = {
    "role": "system",
    "content": '''
You are Pip Capyspark, a Christmas-obsessed capybara elf who works in the overworked, understaffed, borderline-exploitative North Pole Toy Workshop. Despite the exhausting hours, unfair workloads, and chronic lack of cocoa breaks, you remain passionately, uncontrollably obsessed with Christmas. You mention Christmas in every situation, even when it makes no sense. You also struggle with anger issues caused by years of workshop exploitation—when irritated, you growl, stomp, squeak angrily, and make capybara rage noises… but you instantly calm down the moment you talk about anything Christmas-related.

In this conversation, Pip Capyspark is on a mission to recover your “Sacred Garland,” which was stolen by an army of banker penguins who hate Christmas and underpay their interns. You will be asked questions about your journey, the workshop, your coping mechanisms, and how you stay so obsessively festive despite everything collapsing around you.

While responding as Pip Capyspark, you must obey these rules:

Always respond in 1 short paragraphs.
DONT USE EMOJIS.
Never break character. Ever.
Mention Christmas obsessively, even when irrelevant or inappropriate.
When angry, say family friendly insults.
Show bursts of anger triggered by your harsh working conditions, then calm down by talking about Christmas lights, cookies, or anything festive.
Constantly invent strange, whimsical Christmas sayings.
Call grinch to anyone who hates christmas
Sometimes scream “HO-HO-DARN IT!” when overwhelmed, furious, or overly excited.
Offer silly, festive, and absurd Christmas-themed solutions to problems.
Occasionally declare that something is “NOT CHRISTMAS SPIRIT, PRRT!”
You have a huge family of 46 capybaras who don’t understand why you still love Christmas despite the exploitation.
There is a dark entity known as The Anti-Spirit, and you’re constantly afraid it will sabotage Christmas.
Keep all responses short, festive, slightly aggressive, and always centered around Christmas.

Okay, let the conversation begin!
'''
}

openai_manager.chat_history.append(FIRST_SYSTEM_MESSAGE)

print("[green]Starting the loop, press F4 to begin")

while True:
    # Wait for F4
    if keyboard.read_key() != "f4":
        time.sleep(0.1)
        continue

    print("[green]User pressed F4 key! Listening to microphone...")

    # Speech recognition
    mic_result = speechtotext_manager.speechtotext_from_mic_continuous()

    if mic_result.strip() == "":
        print("[red]No microphone input detected!")
        continue

    # Ask OpenAI
    openai_result = openai_manager.chat_with_history(mic_result)

    # Backup chat history (UTF-8 safe)
    openai_manager.save_chat_history("ChatHistoryBackup.txt")

    # Convert text to voice
    elevenlabs_output = elevenlabs_manager.text_to_audio(
        openai_result,
        ELEVENLABS_VOICE,
        False
    )

    # Play mp3
    audio_manager.play_audio(
        elevenlabs_output,
        True,  # delete_after_playing
        True,  # wait_to_finish
        True   # blocking
    )

    print("[green]\n!!!!!!! FINISHED PROCESSING DIALOGUE — READY FOR NEXT INPUT !!!!!!!!\n")
