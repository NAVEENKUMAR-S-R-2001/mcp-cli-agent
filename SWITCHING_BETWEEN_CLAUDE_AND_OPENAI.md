# Complete Guide: Switching Between Claude and OpenAI

## Current Status
**Currently configured for: OpenAI API** ✅

Your application currently uses OpenAI by default. Here's what you need to change to use Claude instead, and vice versa.

---

## Option 1: Using OpenAI (Current Setup) ✅

### Files That Use OpenAI:

#### **1. main.py** (Lines 1-42)
```python
from openai import OpenAI              # ← OpenAI import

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
        self.client = OpenAI(api_key=api_key)  # ← OpenAI client

    async def chat(self, messages):
        response = self.client.chat.completions.create(  # ← OpenAI method
            model=self.model,
            messages=messages
        )
        return response.choices[0].message.content
```

#### **2. core/chat.py** (Lines 1-30)
```python
from openai import OpenAI, APIConnectionError  # ← OpenAI import

class Chat:
    def __init__(self, api_key: str, model: str, clients: dict[str, MCPClient]):
        # SSL handling for OpenAI
        http_client = httpx.Client(verify=ca_bundle, timeout=60.0)
        self.client = OpenAI(api_key=api_key, http_client=http_client)  # ← OpenAI
        # ...
        
        response = self.client.chat.completions.create(  # ← OpenAI method
            model=self.model,
            messages=self.messages,
            tools=tools if tools else None
        )
```

#### **3. .env File**
```env
OPENAI_API_KEY="sk-..."
OPENAI_MODEL="gpt-4o-mini"
```

#### **4. Dependencies (pyproject.toml or requirements.txt)**
```
openai>=1.0.0
```

---

## Option 2: Using Claude (Anthropic) - WHAT NEEDS TO CHANGE

### **Step 1: Install Claude Dependency**

Make sure you have in `requirements.txt` or `pyproject.toml`:
```
anthropic>=0.28.0
```

---

### **Step 2: Modify main.py**

**CHANGE FROM:**
```python
from openai import OpenAI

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
```

**CHANGE TO:**
```python
from anthropic import Anthropic

# ======================
# Claude CONFIG
# ======================
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")

assert ANTHROPIC_API_KEY, "Error: ANTHROPIC_API_KEY cannot be empty. Update .env"

# ======================
# LLM WRAPPER (Claude)
# ======================
class ClaudeService:
    def __init__(self, model, api_key):
        self.model = model
        self.client = Anthropic(api_key=api_key)

    async def chat(self, messages):
        response = self.client.messages.create(
            model=self.model,
            max_tokens=8000,
            messages=messages
        )
        return response.content[0].text
```

**CHANGE THIS PART (in async main()):**

FROM:
```python
ai_service = OpenAIService(
    model=OPENAI_MODEL,
    api_key=OPENAI_API_KEY
)
```

TO:
```python
ai_service = ClaudeService(
    model=CLAUDE_MODEL,
    api_key=ANTHROPIC_API_KEY
)
```

**CHANGE THIS PART (when creating CliChat):**

FROM:
```python
chat = CliChat(
    doc_client=doc_client,
    clients=clients,
    api_key=OPENAI_API_KEY,
    model=OPENAI_MODEL,
)
```

TO:
```python
chat = CliChat(
    doc_client=doc_client,
    clients=clients,
    api_key=ANTHROPIC_API_KEY,
    model=CLAUDE_MODEL,
)
```

---

### **Step 3: Modify core/chat.py**

**REPLACE THE ENTIRE Chat CLASS:**

FROM:
```python
from openai import OpenAI, APIConnectionError

class Chat:
    def __init__(self, api_key: str, model: str, clients: dict[str, MCPClient]):
        # SSL handling
        http_client = httpx.Client(verify=ca_bundle, timeout=60.0)
        self.client = OpenAI(api_key=api_key, http_client=http_client)
        # ...
        response = self.client.chat.completions.create(...)
```

TO:
```python
from anthropic import Anthropic

class Chat:
    def __init__(self, api_key: str, model: str, clients: dict[str, MCPClient]):
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.clients = clients
        self.messages = []

    async def _process_query(self, query: str):
        self.messages.append({"role": "user", "content": query})

    async def run(self, query: str) -> str:
        await self._process_query(query)
        tools = await ToolManager.get_all_tools(self.clients)

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=8000,
                messages=self.messages,
                tools=tools if tools else None
            )
            return response.content[0].text
        except Exception as e:
            print(f"Claude API error: {e}")
            raise
```

---

### **Step 4: Update .env File**

FROM:
```env
OPENAI_API_KEY="sk-..."
OPENAI_MODEL="gpt-4o-mini"
```

TO:
```env
ANTHROPIC_API_KEY="sk-ant-..."
CLAUDE_MODEL="claude-3-5-sonnet-20241022"
```

**Available Claude Models:**
- `claude-3-5-sonnet-20241022` (Latest, recommended)
- `claude-3-opus-20240229` (Most capable, slower)
- `claude-3-haiku-20240307` (Fastest, lower cost)

---

## Quick Comparison Table

| Aspect | OpenAI | Claude (Anthropic) |
|--------|--------|-------------------|
| **Import** | `from openai import OpenAI` | `from anthropic import Anthropic` |
| **Client Init** | `OpenAI(api_key=...)` | `Anthropic(api_key=...)` |
| **API Method** | `client.chat.completions.create()` | `client.messages.create()` |
| **Response** | `response.choices[0].message.content` | `response.content[0].text` |
| **Env Variable** | `OPENAI_API_KEY` | `ANTHROPIC_API_KEY` |
| **Model Config** | `OPENAI_MODEL` | `CLAUDE_MODEL` |
| **Default Model** | `gpt-4o-mini` | `claude-3-5-sonnet-20241022` |
| **Max Tokens Param** | Optional | Required (8000) |

---

## Summary of Files to Change

1. ✏️ **main.py** - Change imports and config (lines 1-50)
2. ✏️ **core/chat.py** - Replace Chat class (lines 1-80)
3. ✏️ **.env** - Update API key and model
4. ✏️ **pyproject.toml or requirements.txt** - Keep anthropic>=0.28.0

**Files that DON'T need changes:**
- ✅ `core/claude.py` (Already has Claude implementation)
- ✅ `core/cli_chat.py` (Message format is compatible)
- ✅ `core/cli.py` (Generic interface)
- ✅ `core/tools.py` (Generic tool handling)

---

## Testing the Switch

After making changes:

### For OpenAI:
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o-mini"
python main.py
```

### For Claude:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export CLAUDE_MODEL="claude-3-5-sonnet-20241022"
python main.py
```

---

## Error Messages & Solutions

### If using Claude config but OpenAI import:
```
Error: OpenAI API key required
```
→ Make sure you updated imports in main.py and core/chat.py

### If using OpenAI config but Claude import:
```
Error: ANTHROPIC_API_KEY cannot be empty
```
→ Check your .env file has correct Anthropic API key

### SSL Certificate errors (OpenAI only):
```
SSL certificate verification failed
```
→ Use `python main.py` instead of `uv run main.py` (as shown in error message)

