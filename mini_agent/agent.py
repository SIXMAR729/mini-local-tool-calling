# --- Mini AI Agent ---
"""
Minimal AI agent with tool-calling support via Ollama.
No databases, no gRPC, no vector stores — just requests + Ollama.
"""
import json
import os
import requests
from dotenv import load_dotenv

from .tools import TOOLS_SCHEMA, execute_tool

# Load .env from project root
load_dotenv()


class MiniAgent:
    """A tiny AI agent that can call local tools via Ollama."""

    def __init__(self):
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
        self.history = [
            {
                "role": "system",
                "content": (
                    "You are a helpful assistant with access to tools. "
                    "Use the provided tools when the user's question requires them. "
                    "For normal conversation, respond directly without calling tools."
                ),
            }
        ]
        print(f"🤖 MiniAgent ready  |  model: {self.model}  |  tools: {len(TOOLS_SCHEMA)}")

    # ------------------------------------------------------------------
    #  Core: send messages to Ollama
    # ------------------------------------------------------------------
    def _call_ollama(self, messages, tools=None):
        """Send a chat request to Ollama and return the response."""
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }
        if tools:
            payload["tools"] = tools

        try:
            resp = requests.post(
                f"{self.ollama_url}/api/chat",
                json=payload,
                timeout=120,
            )
            resp.raise_for_status()
            return resp.json()
        except requests.ConnectionError:
            print("❌ Cannot connect to Ollama. Is it running?")
            print(f"   Tried: {self.ollama_url}")
            return None
        except Exception as e:
            print(f"❌ Ollama error: {e}")
            return None

    # ------------------------------------------------------------------
    #  Chat: the tool-calling loop
    # ------------------------------------------------------------------
    def chat(self, user_message: str) -> str:
        """Process a user message, call tools if needed, return response."""
        self.history.append({"role": "user", "content": user_message})

        # Step 1 — ask the model (with tool definitions)
        result = self._call_ollama(self.history, tools=TOOLS_SCHEMA)
        if not result:
            return "Sorry, I couldn't reach the AI model."

        msg = result.get("message", {})

        # Step 2 — if the model wants to call tool(s), execute them
        tool_calls = msg.get("tool_calls")
        if tool_calls:
            # Append the assistant's tool-call message
            self.history.append(msg)

            for tc in tool_calls:
                fn_name = tc["function"]["name"]
                fn_args = tc["function"].get("arguments", {})

                print(f"   🔧 Tool call: {fn_name}({json.dumps(fn_args)})")
                tool_result = execute_tool(fn_name, fn_args)
                print(f"   📦 Result: {tool_result}")

                # Append tool result to history
                self.history.append({
                    "role": "tool",
                    "content": tool_result,
                })

            # Step 3 — let the model summarize the tool results
            result = self._call_ollama(self.history)
            if not result:
                return "Sorry, the model didn't respond after tool execution."
            msg = result.get("message", {})

        # Save assistant reply in history
        reply = msg.get("content", "")
        self.history.append({"role": "assistant", "content": reply})
        return reply

    # ------------------------------------------------------------------
    #  Interactive REPL
    # ------------------------------------------------------------------
    def run(self):
        """Start an interactive chat session."""
        print("\n💬 Chat with your AI (type 'quit' to exit)\n")

        while True:
            try:
                user_input = input("You: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n👋 Goodbye!")
                break

            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                print("👋 Goodbye!")
                break

            response = self.chat(user_input)
            print(f"\nAI: {response}\n")
