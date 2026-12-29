"""Asks Claude to write a letter. Supplied. The words Claude is given come from your letters.py."""
import os

import anthropic

MODEL = os.getenv("CLAUDE_MODEL") or "claude-opus-5-6"


class Failed(Exception):
    pass


def write(system, message, facts):
    if not os.getenv("ANTHROPIC_API_KEY"):
        known = "\n".join(f"- {k}: {v}" for k, v in facts.items())
        return f"[SAMPLE DRAFT: no Claude key is set]\n\nA letter would be written from these facts:\n{known}"
    try:
        reply = anthropic.Anthropic(timeout=90, max_retries=2).beta.messages.create(
            model=MODEL, max_tokens=4000, system=system, output_config={"effort": "low"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",  # another Claude model answers if this one declines
            messages=[{"role": "user", "content": message}])
    except anthropic.AuthenticationError:
        raise Failed("Claude didn't accept the key. Check ANTHROPIC_API_KEY.")
    except anthropic.APIStatusError as e:
        raise Failed(f"Claude couldn't answer (error {e.status_code}). Your key may have reached its spending limit. Try again in a minute.")
    except anthropic.APIConnectionError:
        raise Failed("Claude couldn't be reached. Try again in a minute.")
    text = "".join(b.text for b in reply.content if b.type == "text").strip()
    if reply.stop_reason != "end_turn" or not text:
        raise Failed(f"Claude stopped before finishing ({reply.stop_reason}). Try again.")
    return text
