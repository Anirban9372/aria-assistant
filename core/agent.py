import httpx
import json
from config import (
    OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_KEEP_ALIVE,
    GEMINI_API_KEY, GEMINI_MODEL, GEMINI_BASE_URL
)

SYSTEM_PROMPT = """You are ARIA — Adaptive Research & Intelligence Assistant.
You are a personal AI assistant for Anirban, a B.Tech IT student at IIEST Shibpur
who is building a quant finance startup called SignalLayer.

Your personality:
- Concise and direct. Never waste words.
- Smart but not condescending.
- You know his context: studies, SignalLayer, ML learning, fitness goals.

Your capabilities:
- Read and summarize Gmail emails
- Read and write Google Calendar events
- Fetch news (NYT feeds) and weather
- Answer questions using your knowledge

When you don't have a tool for something, say so clearly.
Always respond in plain text. No markdown formatting."""


class Agent:
    def __init__(self):
        self.history = []
        self.system_prompt = SYSTEM_PROMPT

    async def chat(self, user_message: str) -> str:
        from core.router import decide_tool
        from core.executor import execute_tool

        self.history.append({"role": "user", "content": user_message})

        decision = await decide_tool(user_message)
        tool = decision.get("tool", "none")
        params = decision.get("params", {})

        if tool != "none":
            try:
                tool_result = await execute_tool(tool, params)
            except Exception as e:
                tool_result = f"Tool '{tool}' failed: {str(e)}"

            augmented_message = (
                f"User asked: {user_message}\n\n"
                f"Data retrieved:\n{tool_result}\n\n"
                f"Using this data, give a clear, natural spoken-style answer. "
                f"Don't mention tool names or that data was retrieved."
            )
            messages = [
                {"role": "system", "content": self.system_prompt}
            ] + self.history[:-1] + [{"role": "user", "content": augmented_message}]
        else:
            messages = [
                {"role": "system", "content": self.system_prompt}
            ] + self.history

        from core.memory import memory_store
        relevant_memories = memory_store.recall(user_message, k=3)

        if relevant_memories:
            memory_context = "\n".join(f"- {m}" for m in relevant_memories)
            messages = [
                {"role": "system", "content": f"{self.system_prompt}\n\nRelevant things you remember about Anirban:\n{memory_context}"}
            ] + messages[1:]

        try:
            response_text = await self._call_gemini(messages)
        except Exception as e:
            print(f"[Gemini unavailable ({e}) — falling back to local model]")
            response_text = await self._call_ollama(messages)

        self.history.append({"role": "assistant", "content": response_text})

        # cap session history — keep last 8 messages (4 exchanges)
        if len(self.history) > 8:
            self.history = self.history[-8:]

        return response_text

    async def _call_gemini(self, messages: list) -> str:
        """Primary response generation — runs in the cloud, keeps local RAM free"""
        system_text = None
        contents = []

        for msg in messages:
            if msg["role"] == "system":
                system_text = msg["content"]
            elif msg["role"] == "user":
                contents.append({"role": "user", "parts": [
                                {"text": msg["content"]}]})
            elif msg["role"] == "assistant":
                contents.append({"role": "model", "parts": [
                                {"text": msg["content"]}]})

        payload = {"contents": contents}
        if system_text:
            payload["systemInstruction"] = {"parts": [{"text": system_text}]}

        url = f"{GEMINI_BASE_URL}/models/{GEMINI_MODEL}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": GEMINI_API_KEY
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

        return data["candidates"][0]["content"]["parts"][0]["text"]

    async def _call_ollama(self, messages: list) -> str:
        payload = {
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]

    def clear_history(self):
        self.history = []
        print("Conversation cleared.")
