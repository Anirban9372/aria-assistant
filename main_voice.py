import asyncio
from core.agent import Agent
from voice.clap_listener import ClapListener
from voice.record import record_until_silence
from voice.transcribe import transcribe_audio, strip_wake_phrase
from voice.speak import speak


async def voice_loop():
    agent = Agent()
    listener = ClapListener()

    print("ARIA voice mode online. Double-clap to activate.\n")

    while True:
        try:
            await asyncio.get_event_loop().run_in_executor(None, listener.listen_for_trigger)

            audio_bytes = record_until_silence()
            if audio_bytes is None:
                print("Too quiet — nothing captured, try again.\n")
                continue
            print("Transcribing...")
            raw_text = await transcribe_audio(audio_bytes)
            text = strip_wake_phrase(raw_text)

            print(f"You said: {text}")

            if not text or len(text.strip()) < 2:
                print("Didn't catch that — try again.\n")
                continue

            response = await agent.chat(text)
            print(f"ARIA: {response}\n")

            await speak(response)

        except Exception as e:
            print(
                f"\n[Hiccup: {type(e).__name__}: {e}] — still listening, try again.\n")
            continue

if __name__ == "__main__":
    asyncio.run(voice_loop())
