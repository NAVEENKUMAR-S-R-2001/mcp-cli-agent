import os
import certifi
import httpx
from openai import OpenAI, APIConnectionError
from mcp_client import MCPClient
from core.tools import ToolManager


class Chat:
    def __init__(self, api_key: str, model: str, clients: dict[str, MCPClient]):
        # Try to use CA bundle, with fallback to development mode
        try:
            ca_bundle = (
                os.getenv("OPENAI_CA_BUNDLE")
                or os.getenv("SSL_CERT_FILE")
                or certifi.where()
            )
            # Try with verify=True first (production)
            http_client = httpx.Client(verify=ca_bundle, timeout=60.0)
        except Exception as e:
            # Fallback: For development/testing when SSL verification fails
            print(f"Warning: SSL verification failed ({e}). Using verify=False for development.")
            http_client = httpx.Client(verify=False, timeout=60.0)

        self.client = OpenAI(api_key=api_key, http_client=http_client)
        self.model = model
        self.clients = clients
        self.messages = []

    async def _process_query(self, query: str):
        self.messages.append({"role": "user", "content": query})

    async def run(self, query: str) -> str:

        await self._process_query(query)

        tools = await ToolManager.get_all_tools(self.clients)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                tools=tools if tools else None
            )
        except APIConnectionError as exc:
            if "SSL" in str(exc) or "certificate" in str(exc).lower():
                raise RuntimeError(
                    "OpenAI connection failed due to SSL certificate issue.\n"
                    "Solutions:\n"
                    "1. Run with: python main.py (not uv run main.py)\n"
                    "2. Or set: OPENAI_CA_BUNDLE=<path_to_cert>\n"
                    "3. Or add to .env: OPENAI_CA_BUNDLE=/path/to/cert\n"
                    f"Original error: {exc}"
                ) from exc
            else:
                raise RuntimeError(
                    "OpenAI connection failed. Check your internet connection and API key."
                ) from exc

        # tool loop (MCP style)
        max_iterations = 10
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            # tool call case - only if there are tool calls in the response
            if (response.choices[0].message.tool_calls and
                len(response.choices[0].message.tool_calls) > 0):

                tool_results = await ToolManager.execute_openai_tool_calls(
                    self.clients,
                    response.choices[0].message.tool_calls
                )

                # Append the assistant message with tool calls
                self.messages.append({
                    "role": "assistant",
                    "content": response.choices[0].message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in response.choices[0].message.tool_calls
                    ]
                })

                # Append each tool result
                for tool_result in tool_results:
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_result["tool_call_id"],
                        "content": tool_result["content"]
                    })

                try:
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=self.messages,
                        tools=tools if tools else None
                    )
                except APIConnectionError as exc:
                    if "SSL" in str(exc) or "certificate" in str(exc).lower():
                        raise RuntimeError(
                            "OpenAI connection failed due to SSL certificate issue.\n"
                            "Solutions:\n"
                            "1. Run with: python main.py (not uv run main.py)\n"
                            "2. Or set: OPENAI_CA_BUNDLE=<path_to_cert>\n"
                            "3. Or add to .env: OPENAI_CA_BUNDLE=/path/to/cert\n"
                            f"Original error: {exc}"
                        ) from exc
                    else:
                        raise RuntimeError(
                            "OpenAI connection failed. Check your internet connection and API key."
                        ) from exc

            else:
                # No more tool calls, break out of loop
                break

        # final output
        return response.choices[0].message.content or ""
