import asyncio
from core.agent import Agent


async def main():
    agent = Agent()
    print("ARIA online. Type 'quit' to exit, 'clear' to reset conversation.\n")

    while True:
        try:
            user_input = input("You: ").strip()

            if not user_input:
                continue
            if user_input.lower() == "quit":
                print("ARIA: Shutting down.")
                break
            if user_input.lower() == "clear":
                agent.clear_history()
                continue

            print("ARIA: thinking...", end="\r")
            response = await agent.chat(user_input)
            print(f"ARIA: {response}\n")

        except KeyboardInterrupt:
            print("\nARIA: Shutting down.")
            break

if __name__ == "__main__":
    asyncio.run(main())
