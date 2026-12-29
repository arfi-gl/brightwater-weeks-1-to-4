"""Asks Claude to write a letter, and logs the call. Supplied. The words Claude is given come from your letters.py.

New in Week 3: each call is logged for the AI costs page. And if your letters.py has a function called finish(text, facts),
the letter goes through it before anyone sees it.
"""
import os
import time

import anthropic

from . import calls, letters

MODEL = os.getenv("CLAUDE_MODEL") or "claude-opus-5-6"
calls.setup()


class Failed(Exception):
    pass


def write(system, message, facts):
    if not os.getenv("ANTHROPIC_API_KEY"):
        known = "\n".join(f"- {k}: {v}" for k, v in facts.items())
        return f"[SAMPLE DRAFT: no Claude key is set]\n\nA letter would be written from these facts:\n{known}"
    started = time.monotonic()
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
    good = reply.stop_reason == "end_turn" and bool(text)
    calls.add("letter", reply.model, reply.usage.input_tokens, reply.usage.output_tokens, time.monotonic() - started, good)
    if not good:
        raise Failed(f"Claude stopped before finishing ({reply.stop_reason}). Try again.")
    return letters.finish(text, facts) if hasattr(letters, "finish") else text
