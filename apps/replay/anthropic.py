"""Stands in for Anthropic's library in the demo's CRMs. It replays letters Claude Opus 5.6 really wrote on 23 December 2026.

Nothing is sent anywhere and nothing is charged. Each of the 25 donors who can have a letter has one.
"""
import json
import time
from pathlib import Path
from types import SimpleNamespace as N

LETTERS = json.loads((Path(__file__).parent / "letters.json").read_text(encoding="utf-8"))


class AnthropicError(Exception):
    pass


class APIStatusError(AnthropicError):
    status_code = 0


class AuthenticationError(APIStatusError):
    pass


class APIConnectionError(AnthropicError):
    pass


def create(**asked):
    said = asked["messages"][0]["content"]
    named = "first name: " in said  # from Week 3 the CRM leaves names out, and puts them back itself
    for x in LETTERS:
        facts = x["facts"]
        if all(v in said for k, v in facts.items() if k != "purpose" and (named or k not in ("first name", "signed by"))):
            time.sleep(1)
            text = x["text"]
            if not named:
                text = text.rsplit(facts["signed by"], 1)[0].replace(facts["first name"], "[first name]") + "[signed by]"
            return N(model="claude-opus-5-6", stop_reason="end_turn", content=[N(type="text", text=text)],
                     usage=N(input_tokens=x["input_tokens"], output_tokens=x["output_tokens"]))
    raise APIConnectionError("There is no saved letter for these facts")


def Anthropic(**_):
    return N(beta=N(messages=N(create=create)), messages=N(create=create))
