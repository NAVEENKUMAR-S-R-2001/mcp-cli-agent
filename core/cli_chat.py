from typing import List, Tuple
from mcp.types import Prompt, PromptMessage
from anthropic.types import MessageParam

from core.chat import Chat
from mcp_client import MCPClient


class CliChat(Chat):
    def __init__(
        self,
        doc_client: MCPClient,
        clients: dict[str, MCPClient],
        api_key: str,
        model: str,
    ):
        super().__init__(api_key=api_key, model=model, clients=clients)

        self.doc_client = doc_client

    async def list_prompts(self) -> list[Prompt]:
        return await self.doc_client.list_prompts()

    async def list_docs_ids(self) -> list[str]:
        return await self.doc_client.read_resource("docs://documents")

    async def get_doc_content(self, doc_id: str) -> str:
        return await self.doc_client.read_resource(f"docs://documents/{doc_id}")

    async def get_prompt(
        self, command: str, doc_id: str
    ) -> list[PromptMessage]:
        return await self.doc_client.get_prompt(command, {"doc_id": doc_id})

    async def _extract_resources(self, query: str) -> str:
        mentions = [w[1:] for w in query.split() if w.startswith("@")]

        doc_ids = await self.list_docs_ids()
        mentioned_docs: list[Tuple[str, str]] = []

        for doc_id in doc_ids:
            if doc_id in mentions:
                content = await self.get_doc_content(doc_id)
                mentioned_docs.append((doc_id, content))

        return "".join(
            f'\n<document id="{doc_id}">\n{content}\n</document>\n'
            for doc_id, content in mentioned_docs
        )

    async def _process_command(self, query: str) -> bool:
        if not query.startswith("/"):
            return False

        parts = query.split()
        command = parts[0].replace("/", "")

        if len(parts) < 2:
            return False

        doc_id = parts[1]

        # Strip @ symbol if present (for compatibility with @doc_id syntax)
        if doc_id.startswith("@"):
            doc_id = doc_id[1:]

        # Get the prompt messages from the MCP server
        messages = await self.doc_client.get_prompt(
            command,
            {"doc_id": doc_id}
        )

        # Convert and add prompt messages to the conversation
        self.messages += convert_prompt_messages_to_message_params(messages)

        # Also fetch and include the actual document content in the context
        try:
            doc_content = await self.get_doc_content(doc_id)
            self.messages.append({
                "role": "user",
                "content": f"Here is the document content:\n\n{doc_content}"
            })
        except Exception as e:
            print(f"Error fetching document {doc_id}: {e}")

        return True

    async def _process_query(self, query: str):
        if await self._process_command(query):
            return

        context = await self._extract_resources(query)

        prompt = f"""
User question:
{query}

Context:
{context}

Answer directly and concisely.
Do NOT mention context.
"""

        self.messages.append({
            "role": "user",
            "content": prompt
        })


# =========================
# CONVERSION HELPERS
# =========================

def convert_prompt_message_to_message_param(
    prompt_message: PromptMessage,
) -> MessageParam:

    role = "user" if prompt_message.role == "user" else "assistant"
    content = prompt_message.content

    if isinstance(content, dict):
        if content.get("type") == "text":
            return {
                "role": role,
                "content": content.get("text", "")
            }

    if isinstance(content, list):
        text_blocks = []

        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_blocks.append(
                    {"type": "text", "text": item.get("text", "")}
                )

        if text_blocks:
            return {
                "role": role,
                "content": text_blocks
            }

    return {"role": role, "content": ""}


def convert_prompt_messages_to_message_params(
    prompt_messages: List[PromptMessage],
) -> List[MessageParam]:

    return [
        convert_prompt_message_to_message_param(msg)
        for msg in prompt_messages
    ]