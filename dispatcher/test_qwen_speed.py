"""Quick test to check Qwen response time"""
import asyncio
import time
from llm.ollama import OllamaClient, OllamaMessage

async def test_qwen():
    client = OllamaClient(
        base_url="http://localhost:11434",
        model="qwen3:30b-a3b-q4_K_M",
        timeout=60
    )

    print("Testing Qwen response time...")
    print("Sending: 'Hello, how are you?'")

    start = time.time()
    try:
        response = await client.chat(
            messages=[OllamaMessage(role="user", content="Hello, how are you?")],
            temperature=0.7
        )
        elapsed = time.time() - start
        print(f"\n[OK] Response received in {elapsed:.1f} seconds")
        print(f"Response: {response.content[:100]}")
        return elapsed
    except asyncio.TimeoutError:
        elapsed = time.time() - start
        print(f"\n[TIMEOUT] after {elapsed:.1f} seconds")
        return None
    except Exception as e:
        elapsed = time.time() - start
        print(f"\n[ERROR] after {elapsed:.1f} seconds: {e}")
        return None

if __name__ == "__main__":
    asyncio.run(test_qwen())
