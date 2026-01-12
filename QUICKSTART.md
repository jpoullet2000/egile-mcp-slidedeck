# Quick Start - Egile MCP Slide Deck Generator

Get started with slide deck generation in 5 minutes.

## 1. Install

```bash
pip install -e .
```

## 2. Configure

Create `.env`:

```bash
# At least one LLM API key
XAI_API_KEY=your_key_here
# OR
ANTHROPIC_API_KEY=your_key_here
# OR
OPENAI_API_KEY=your_key_here

# Optional: For images
REPLICATE_API_TOKEN=your_token_here
```

## 3. Test Basic Workflow

```python
from egile_mcp_slidedeck.deck_service import DeckService

service = DeckService()

# Start deck
result = service.start_new_deck("My Presentation", audience="general")
deck_id = result["deck_id"]

# Add slides
service.add_slide_to_deck(
    deck_id=deck_id,
    content="Welcome to my presentation about AI",
    slide_type="title"
)

service.add_slide_to_deck(
    deck_id=deck_id,
    content="AI is transforming every industry with automation and insights",
    slide_type="content"
)

# Export
service.export_deck(deck_id, "my_presentation.pptx")
```

## 4. Use as MCP Server

For Claude Desktop, add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "slidedeck": {
      "command": "python",
      "args": ["-m", "egile_mcp_slidedeck.server"]
    }
  }
}
```

Then ask Claude:
> "Create a 5-slide presentation about AI for CTOs"

## 5. Advanced: With Images

```python
service.add_slide_to_deck(
    deck_id=deck_id,
    content="Cloud infrastructure powers modern applications",
    slide_type="content",
    include_image=True,
    image_prompt="modern cloud data center",
    temperature=0.5
)
```

## Temperature Guide

- `0.3` - Technical precision (engineer/CTO slides)
- `0.5` - Balanced (general professional)
- `0.7` - Creative engagement (CEO/marketing slides)

## Audience Options

- `"ceo"` - Executive focus, business impact
- `"cto"` - Technical leadership, architecture
- `"engineer"` - Implementation details, code
- `"general"` - Balanced professional content

## Next Steps

- See [README.md](README.md) for full documentation
- Run `example.py` for complete examples
- Run `test_mcp_simulation.py` to test all tools
