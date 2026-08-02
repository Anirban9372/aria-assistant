# ARIA — Personal AI Assistant

A local-first personal assistant built from scratch: Gmail, Google Calendar (read + write), weather, NYT news, persistent cross-session memory, and a clap-triggered voice interface. Built as a learning project while figuring out LLM tool-calling, async Python, and voice pipelines from zero prior experience with any of it.

**Status: ~70–80% vibecoded.** Built in a single extended session with heavy AI assistance (Claude) — architecture decisions, debugging, and code were largely AI-driven with the author directing scope, testing every step, and learning the concepts as we went. Known bugs remain (see below). Picking this back up for cleanup and hardening.

---

## What it actually does

- **Gmail** — reads and summarizes recent emails
- **Google Calendar** — reads upcoming events *and* creates new ones from natural language ("schedule a meeting tomorrow 5-6pm")
- **Weather** — live conditions via wttr.in
- **News** — NYT RSS feeds (Technology, World, Business, Science) + Economic Times markets
- **Memory** — permanent, cross-session recall via ChromaDB (local vector store), survives full restarts
- **Voice mode** — double-clap to activate, speaks your command, transcribes via Gemini's audio input, routes through the same tool pipeline as text mode, replies out loud via edge-tts

## Architecture
Input (text or voice)
↓
Fast keyword router (instant, no LLM call for obvious requests)
↓ (if ambiguous)
qwen2.5:1.5b — local, tiny model, tool-selection only
↓
Tool executor (gmail / calendar / weather / news / memory)
↓
Gemini (gemini-flash-latest) — cloud, primary response generation
↓ (if Gemini fails)
gemma3:4b — local Ollama, fallback only

**Why this split:** built on an 8GB RAM laptop with no usable GPU (AMD Radeon 610M iGPU isn't supported by ROCm, confirmed via `ollama ps` showing 100% CPU). Running the full conversational model locally pinned RAM at 92%+ and pushed into swap. Moving primary generation to Gemini's free tier dropped resident memory from ~4GB to ~1.2GB while also being faster. Router stays local (small, free, fast enough). Memory embeddings stay local (privacy, and the model is tiny — 90MB ONNX encoder, not an LLM).

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install httpx feedparser python-dateutil chromadb sounddevice edge-tts numpy
pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client
sudo apt install mpg123
```

You'll need:
- A Google Cloud project with Gmail API + Calendar API enabled, OAuth credentials downloaded as `credentials.json` in the project root
- A Gemini API key from [aistudio.google.com](https://aistudio.google.com), exported as `GEMINI_API_KEY`
- Ollama installed locally with `qwen2.5:1.5b` (router) and `gemma3:4b` (fallback) pulled

```bash
ollama pull qwen2.5:1.5b
ollama pull gemma3:4b
```

## Running it

Text mode:
```bash
python3 main.py
```

Voice mode (double-clap to talk):
```bash
python3 main_voice.py
```

## Known issues / next steps

- Occasional silent exceptions in voice loop surface as blank `[Hiccup: ]` errors — error messages need better surfacing (in progress)
- Silence-detection threshold for ending a voice recording is calibrated for one specific mic/room; not portable as-is
- LLM-generated facts (nutrition estimates, trivia) are sometimes wrong and stated with false confidence — no source verification layer exists
- No dashboard yet (planned: FastAPI + browser cards for weather/calendar/news at a glance)
- Wake phrase is a clap-clap gesture, not actual "Hey ARIA" voice detection (no pretrained model exists for that phrase; training one is future work)
- Memory occasionally stores garbled entries if multiple commands get sent without line breaks between them — needs input sanitization

## Credit

Built collaboratively with Claude (Anthropic) as an extended pair-programming / teaching session — most implementation code, debugging, and architecture decisions were AI-authored with the author directing requirements, testing each step on real hardware, and learning async Python, LLM tool-calling patterns, and audio pipelines throughout.
