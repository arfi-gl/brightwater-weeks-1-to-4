# /// script
# requires-python = ">=3.13"
# dependencies = ["fastapi==0.167.0", "jinja2>=3.1,<4", "anthropic==1.17.0", "pytest>=8,<10"]
# ///
"""One test for each Week 1 defect that your version fixes. Write at least three.

    uv run week02/test_my_fixes.py

A good test fails on the vendor's tool and passes on your work. The self-check tries both.
"""
from helpers import donor, follow_ups, problems_with  # noqa: F401  (helpers.py explains each one)


def test_example_a_gift_from_last_week_is_too_recent_to_chase():
    """An example of the pattern. It isn't one of the vendor's defects, so it doesn't count."""
    new = donor("1", gifts=[("2026-11-25", 80, None)])
    assert follow_ups(new) == []


# Your tests go here. Start each name with test_ and say what should happen.


if __name__ == "__main__":
    import sys

    import pytest
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
