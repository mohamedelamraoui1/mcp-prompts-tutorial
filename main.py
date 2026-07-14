"""FastMCP Prompts Example — an educational MCP server.

This server demonstrates the three most common ways to define MCP
*prompts* — reusable, parameterized message templates that MCP clients
(Claude Desktop, IDEs, custom agents, ...) can discover and render:

1. Simple string prompt          -> ``research_prompt``
2. Parameterized prompt with     -> ``summarize_prompt``
   optional and constrained arguments
3. Multi-message conversation    -> ``code_review_prompt``
   built from ``Message`` objects

Run it:
    uv run main.py          # stdio transport (default)
    fastmcp dev main.py     # open the interactive MCP Inspector

Docs: https://gofastmcp.com/servers/prompts
"""

from typing import Literal

from fastmcp import FastMCP
from fastmcp.prompts.prompt import Message

# Every FastMCP server starts with a named instance. The name is what
# clients display when they connect to the server.
mcp = FastMCP(
    name="prompt-examples",
    instructions="An educational server showcasing MCP prompt patterns.",
)


# ---------------------------------------------------------------------------
# 1. The simplest prompt: return a plain string.
#    FastMCP wraps it in a single `user` message automatically.
#    The function name becomes the prompt name and the docstring
#    becomes its description — both are shown to the client.
# ---------------------------------------------------------------------------
@mcp.prompt(tags={"research"})
def research_prompt(topic: str) -> str:
    """Generate a structured research prompt for a given topic."""
    return (
        f"You are a meticulous research assistant. Research the topic: {topic}.\n\n"
        "Structure your answer as:\n"
        "1. Overview — what it is and why it matters\n"
        "2. Key concepts — the 3-5 ideas someone must understand\n"
        "3. Current state — recent developments and open questions\n"
        "4. Sources — where to read more\n\n"
        "Cite sources where possible and flag any uncertainty explicitly."
    )


# ---------------------------------------------------------------------------
# 2. A parameterized prompt: arguments can be optional (defaults) or
#    constrained (`Literal`). Clients see the full argument schema and
#    can build a form/UI from it before rendering the prompt.
# ---------------------------------------------------------------------------
@mcp.prompt(
    name="summarize_prompt",
    description="Summarize any text at a chosen length and tone.",
    tags={"writing"},
)
def summarize_prompt(
    text: str,
    length: Literal["short", "medium", "detailed"] = "medium",
    tone: Literal["neutral", "casual", "formal"] = "neutral",
) -> str:
    """Summarize `text` with configurable length and tone."""
    length_guide = {
        "short": "in 2-3 sentences",
        "medium": "in one solid paragraph",
        "detailed": "in several paragraphs with bullet-point highlights",
    }
    return (
        f"Summarize the following text {length_guide[length]}, "
        f"using a {tone} tone. Preserve key facts and numbers.\n\n"
        f"---\n{text}\n---"
    )


# ---------------------------------------------------------------------------
# 3. A multi-message prompt: return a list of `Message` objects to seed a
#    whole conversation (e.g. priming the assistant's behavior before the
#    user's actual request).
# ---------------------------------------------------------------------------
@mcp.prompt(tags={"code"})
def code_review_prompt(code: str, language: str = "python") -> list[Message]:
    """Set up a code-review conversation for a snippet of code."""
    return [
        Message(
            f"You are a senior {language} engineer doing a code review. "
            "Focus on correctness first, then readability and performance. "
            "For each issue, explain *why* it matters and show a fix.",
            role="user",
        ),
        Message(
            "Understood. Share the code and I will review it, "
            "ranking issues from most to least severe.",
            role="assistant",
        ),
        Message(
            f"Please review this {language} code:\n\n```{language}\n{code}\n```",
            role="user",
        ),
    ]


if __name__ == "__main__":
    # Default transport is stdio — ideal for local clients like
    # Claude Desktop. Swap in `mcp.run(transport="http", port=8000)`
    # to serve over HTTP instead.
    mcp.run()