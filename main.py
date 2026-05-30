import asyncio
import sys
import os
from dotenv import load_dotenv
from contextlib import AsyncExitStack

from openai import OpenAI

from mcp_client import MCPClient
from core.cli_chat import CliChat
from core.cli import CliApp

load_dotenv()

# ======================
# OpenAI CONFIG
# ======================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

assert OPENAI_API_KEY, "Error: OPENAI_API_KEY cannot be empty. Update .env"


# ======================
# LLM WRAPPER (OpenAI)
# ======================
class OpenAIService:
    def __init__(self, model, api_key):
        self.model = model
        self.client = OpenAI(api_key=api_key)

    async def chat(self, messages):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages
        )
        return response.choices[0].message.content


async def main():

    ai_service = OpenAIService(
        model=OPENAI_MODEL,
        api_key=OPENAI_API_KEY
    )

    server_scripts = sys.argv[1:]
    clients = {}

    command, args = (
        ("uv", ["run", "mcp_server.py"])
        if os.getenv("USE_UV", "0") == "1"
        else ("python", ["mcp_server.py"])
    )

    async with AsyncExitStack() as stack:

        doc_client = await stack.enter_async_context(
            MCPClient(command=command, args=args)
        )

        clients["doc_client"] = doc_client

        for i, server_script in enumerate(server_scripts):

            client_id = f"client_{i}_{server_script}"

            client = await stack.enter_async_context(
                MCPClient(command="uv", args=["run", server_script])
            )

            clients[client_id] = client

        chat = CliChat(
            doc_client=doc_client,
            clients=clients,
            api_key=OPENAI_API_KEY,
            model=OPENAI_MODEL,
        )

        cli = CliApp(chat)

        await cli.initialize()
        await cli.run()


if __name__ == "__main__":

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(
            asyncio.WindowsProactorEventLoopPolicy()
        )

    asyncio.run(main())