"""Command-line entry point: python -m voice_agent"""
import argparse

from . import config
from .agent import VoiceAgent

EXIT_WORDS = {"tschüss", "stopp", "beenden", "exit", "quit"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Simple voice AI agent")
    parser.add_argument("--text", action="store_true", help="type instead of speaking (no microphone needed)")
    parser.add_argument("--mute", action="store_true", help="don't read answers aloud")
    args = parser.parse_args()

    if not config.API_KEY:
        raise SystemExit("API_KEY fehlt. Lege eine .env-Datei an (siehe .env.example).")

    agent = VoiceAgent()
    speaker = None
    if not args.mute:
        from .audio import Speaker
        speaker = Speaker(config.LANGUAGE)

    print("Voice Agent gestartet. Sag 'Tschüss' zum Beenden.\n")
    try:
        while True:
            if args.text:
                user_text = input("Du: ").strip()
            else:
                from .audio import record_until_enter
                input("Enter drücken und sprechen ... ")
                wav, seconds = record_until_enter(config.SAMPLE_RATE)
                if seconds < 0.5:
                    print("Zu kurz, bitte nochmal.\n")
                    continue
                user_text = agent.transcribe(wav)
                print(f"Du: {user_text}")

            if not user_text:
                continue
            if user_text.lower().strip(" .!?") in EXIT_WORDS:
                print("Agent: Bis bald!")
                if speaker:
                    speaker.say("Bis bald!")
                break

            answer = agent.reply(user_text)
            print(f"Agent: {answer}\n")
            if speaker:
                speaker.say(answer)
    except KeyboardInterrupt:
        print("\nBeendet.")


if __name__ == "__main__":
    main()
