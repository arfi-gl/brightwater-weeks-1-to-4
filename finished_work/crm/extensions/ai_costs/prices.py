"""What each model costs, in dollars for a million tokens. A token is a piece of a word: about 1,000 tokens make 550 words.

Prices change. Check them at https://platform.claude.com/docs/en/about-claude/pricing before you quote them to a client.
"""
CHECKED = "2026-12-23"
PRICES = {
    "claude-opus-5-6": {"input": 4.00, "output": 20.00},
    "claude-sonnet-5-6": {"input": 2.00, "output": 10.00},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
    "claude-opus-4-8": {"input": 5.00, "output": 25.00},  # may answer if Opus 5.6 declines
    "qwen3.5:4b": {"input": 0, "output": 0},  # runs on your own computer: no fee, but it isn't free
}
