from typing import List, Optional
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.styles import Style
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.auto_suggest import AutoSuggest, Suggestion
from prompt_toolkit.document import Document
from prompt_toolkit.buffer import Buffer

from core.cli_chat import CliChat


class CommandAutoSuggest(AutoSuggest):
    def __init__(self, prompts: List):
        self.prompts = prompts
        self.prompt_dict = {p.name: p for p in prompts}

    def get_suggestion(self, buffer: Buffer, document: Document) -> Optional[Suggestion]:
        text = document.text

        if not text.startswith("/"):
            return None

        parts = text[1:].split()

        if len(parts) == 1:
            cmd = parts[0]

            if cmd in self.prompt_dict:
                prompt = self.prompt_dict[cmd]
                return Suggestion(f" {prompt.arguments[0].name}")

        return None


class UnifiedCompleter(Completer):
    def __init__(self):
        self.prompts = []
        self.prompt_dict = {}
        self.resources = []

    def update_prompts(self, prompts: List):
        self.prompts = prompts
        self.prompt_dict = {p.name: p for p in prompts}

    def update_resources(self, resources: List):
        self.resources = resources

    def get_completions(self, document, complete_event):
        text = document.text
        text_before_cursor = document.text_before_cursor

        # @ resource completion
        if "@" in text_before_cursor:
            last_at = text_before_cursor.rfind("@")
            prefix = text_before_cursor[last_at + 1:]

            for r in self.resources:
                if isinstance(r, str) and r.lower().startswith(prefix.lower()):
                    yield Completion(r, start_position=-len(prefix))
            return

        # / command completion
        if text.startswith("/"):
            parts = text[1:].split()

            if len(parts) <= 1 and not text.endswith(" "):
                cmd_prefix = parts[0] if parts else ""

                for p in self.prompts:
                    if p.name.startswith(cmd_prefix):
                        yield Completion(
                            p.name,
                            start_position=-len(cmd_prefix),
                            display=f"/{p.name}",
                            display_meta=p.description or "",
                        )
                return


class CliApp:
    def __init__(self, agent: CliChat):
        self.agent = agent

        self.resources = []
        self.prompts = []

        self.completer = UnifiedCompleter()
        self.command_autosuggester = CommandAutoSuggest([])

        self.kb = KeyBindings()

        @self.kb.add("/")
        def _(event):
            buf = event.app.current_buffer
            buf.insert_text("/")
            buf.start_completion(select_first=False)

        @self.kb.add("@")
        def _(event):
            buf = event.app.current_buffer
            buf.insert_text("@")
            buf.start_completion(select_first=False)

        self.session = PromptSession(
            completer=self.completer,
            history=InMemoryHistory(),
            key_bindings=self.kb,
            style=Style.from_dict(
                {
                    "completion-menu.completion": "bg:#222222 #ffffff",
                    "completion-menu.completion.current": "bg:#444444 #ffffff",
                }
            ),
            complete_while_typing=True,
            complete_in_thread=True,
            auto_suggest=self.command_autosuggester,
        )

    async def initialize(self):
        await self.refresh_resources()
        await self.refresh_prompts()

    async def refresh_resources(self):
        try:
            self.resources = await self.agent.list_docs_ids()
            self.completer.update_resources(self.resources)
        except Exception as e:
            print("Resource error:", e)

    async def refresh_prompts(self):
        try:
            self.prompts = await self.agent.list_prompts()
            self.completer.update_prompts(self.prompts)
            self.command_autosuggester = CommandAutoSuggest(self.prompts)
            self.session.auto_suggest = self.command_autosuggester
        except Exception as e:
            print("Prompt error:", e)

    async def run(self):
        while True:
            try:
                user_input = await self.session.prompt_async("> ")

                if not user_input.strip():
                    continue

                response = await self.agent.run(user_input)
                print("\nResponse:\n", response)

            except KeyboardInterrupt:
                break