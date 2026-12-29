# /// script
# requires-python = ">=3.13"
# dependencies = ["fastapi==0.167.0", "jinja2>=3.1,<4", "anthropic==1.17.0", "pytest>=8,<10"]
# ///
"""One test for each Week 1 defect that your version fixes."""
from helpers import donor, follow_ups, problems_with

APPEAL = [("2026-11-19", "mass_email")]


def test_a_mass_email_does_not_hide_someone_waiting_for_thanks():
    joseph = donor("1", gifts=[("2026-10-06", 2000, None)], contacts=APPEAL)
    assert [i["reason"] for i in follow_ups(joseph)] == ["not thanked"]


def test_nobody_who_asked_to_be_left_alone_is_listed():
    assert follow_ups(donor("1", gifts=[("2026-10-06", 2000, None)], do_not_contact=1)) == []


def test_a_failed_payment_gets_an_offer_of_help_not_thanks():
    kenneth = donor("1", gifts=[("2026-11-05", 45, None, "failed")], monthly="failing")
    assert [i["reason"] for i in follow_ups(kenneth)] == ["payment failed"]


def test_nothing_goes_to_someone_who_has_left():
    betty = donor("1", gifts=[("2026-10-06", 500, None)], owner="s_grace", portfolio_owner="s_peter")
    assert follow_ups(betty)[0]["owner_id"] == "s_grace"


def test_two_records_for_one_person_are_one_row():
    pat = donor("1", gifts=[("2026-10-06", 2000, None)], email="pat@example.org")
    patricia = donor("2", gifts=[("2026-10-08", 3000, None)], email="PAT@example.org")
    assert len(follow_ups(pat, patricia)) == 1


def test_a_story_about_a_child_is_stopped():
    good = "Dear First1,\n\nThank you for your gift of $50.00 on 20 October 2026.\n\nBen Adeyemi"
    assert problems_with(good) == []
    assert problems_with(good.replace("\n\nBen", " Your child is doing well.\n\nBen"))


if __name__ == "__main__":
    import sys

    import pytest
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
