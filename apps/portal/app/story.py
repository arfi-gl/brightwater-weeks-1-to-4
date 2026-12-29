"""Everything learners receive: what it is, who it's from and when it arrives. The words come from the week folders.

when: (day, early)  arrives at 9 am on that day of the learner's own week, or sooner if they do the step named in early
      "end"         arrives when the learner's own deadline passes. These hold answers, so they never go sooner
      None          only when the course team sends it to one learner
"""
from dataclasses import dataclass, field

LAST_WEEK = 4
COMPLAINTS = ["betty_lindqvist", "joseph_kirkland", "joshua_underwood", "kenneth_sterling", "patricia_hale"]
STEPS = {"interview": "when they finish the interview", "tool_link": "when they add the link to their tool",
         "letters_work": "when they say their letters work"}


@dataclass(frozen=True)
class Item:
    key: str
    week: int
    title: str
    when: object
    mails: tuple = ()  # paths under the course folder
    files: dict = field(default_factory=dict)  # title: path. A .md file is shown as a page, anything else downloads


def _w(n, path):
    return f"week0{n}/learner_docs/{path}"


def _end(n, *mails):
    return Item(f"w{n}_end", n, f"Week {n} summary" + (", and the board's new question" if n == 4 else ", and Mercy's message" if n == 1 else ""),
                "end", (*mails, "portal/messages/summary.md"), {f"Week {n} summary": f"week0{n}/course_team/checkpoint_week0{n}.md"})


def _finished(n, name, title):
    return Item(f"w{n}_finished", n, title, None, ("portal/messages/finished_files.md",), {title: f"files/{name}"})


ITEMS = [
    Item("w1_start", 1, "Welcome, client brief and week guide", (1, None), ("portal/messages/welcome.md",),
         {"Client brief": _w(1, "before_interview/client_brief.md"), "Week 1 guide": _w(1, "before_interview/week_guide.md")}),
    Item("w1_tool", 1, "Starting repo and DonorBase login", (2, "interview"), ("portal/messages/after_interview.md",),
         {"Starting repo (zip)": "files/starting_repo.zip", "Deployment guide": _w(1, "start/deployment_guide.md"), "Vendor's note": _w(1, "start/vendor_note.md")}),
    Item("w1_complaint", 1, "Luke forwards one complaint", (3, "tool_link"), (_w(1, "complaints/{complaint}.md"),)),
    Item("w1_friday", 1, "Luke: Can we send this week's letters?", (3, None), (_w(1, "midweek/friday_letters.md"),)),
    _end(1, _w(1, "after_submission/mercy_message.md")),
    Item("w2_start", 2, "Luke: What do we do on Mondays now?", (1, None), (_w(2, "start/luke_message.md"),),
         {"Week 2 guide": _w(2, "start/week_guide.md"), "Setup guide": _w(2, "start/setup_guide.md"), "What the team said": _w(2, "start/staff_replies.md"),
          "Week 2 files (zip)": "files/week02.zip"}),
    Item("w2_linda", 2, "Grace: Linda Hargrove", (4, "letters_work"), (_w(2, "midweek/linda_hargrove.md"),)),
    _end(2),
    _finished(2, "week02_finished.zip", "Finished files for Week 2 (zip)"),
    Item("w3_start", 3, "Howard: Before I agree to this", (1, None), (_w(3, "start/howard_message.md"), _w(3, "start/luke_trial.md")),
         {"Week 3 guide": _w(3, "start/week_guide.md"), "Run a model on your own computer (optional)": _w(3, "start/local_model.md"), "Week 3 files (zip)": "files/week03.zip"}),
    Item("w3_howard", 3, "Howard writes again", (4, None), (_w(3, "day4/howard_reply.md"),)),
    _end(3),
    _finished(3, "week03_finished.zip", "Finished files for Week 3 (zip)"),
    Item("w4_start", 4, "Luke: I think we've done it!", (1, None), (_w(4, "start/luke_message.md"),),
         {"Week 4 guide": _w(4, "start/week_guide.md"), "Week 4 files (zip)": "files/week04.zip"}),
    Item("w4_staff", 4, "What Grace, Carla and Ben said", (4, None), (_w(4, "day4/staff_replies.md"),)),
    _end(4, _w(4, "after_submission/howard_message.md")),
    _finished(4, "week04_catch_up.zip", "Catch-up repo for Weeks 2 to 4 (zip)"),
]
BY_KEY = {i.key: i for i in ITEMS}
ORDER = {i.key: n for n, i in enumerate(ITEMS)}

# The learner's note to the client: (who to, which email they reply to, most words, what to say above the box)
NOTES = {
    1: ("Luke", "w1_friday", 500, "Answer his question first. Then say what you found and what you'd fix first. One page."),
    2: ("Luke", "w2_start", 500, "Send this when your page is working: who goes first, who has to wait, and what your page can't do. Less than a page."),
    3: ("Howard", "w3_start", 750, "Up to a page and a half: what it costs, what it's worth, where the data goes, which model you recommend, and what happens after January."),
    4: ("Luke", "w4_start", 450, "He asked, \"Can I say that?\" Answer first, then give him words he could read to the board. One page."),
}
FOLDER = "crm/extensions/follow_up_list/"
# What goes in each week's zip. {path in the learner's repo: what it is}. A path ending in / means the whole folder
HAND_IN = {
    1: {"week01/problem_statement.md": "The problem in your own words", "week01/success_measures.md": "Success measures", "week01/discovery.md": "Systems, records and risks",
        "week01/ai_review.md": "The AI's review", "week01/defect_log.md": "Defect log"},
    2: {"week02/scope.md": "Scope", "week02/rules.md": "Your rules and five donors", FOLDER + "rules.py": "Who is on the list", FOLDER + "letters.py": "What the AI is told",
        FOLDER + "checks.py": "What stops a bad letter", "week02/test_my_fixes.py": "Your tests", "week02/letters.md": "Your first and improved letters", "week02/midweek.md": "What changed on day 4"},
    3: {"week03/pass_mark.md": "Your pass mark", "week03/model_scores.csv": "Your scores", "week03/model_results.md": "What each model did", "crm/extensions/ai_costs/costs.py": "Your sums",
        FOLDER: "Your follow-up list, version 1.1", "week03/data_map.md": "Where the data goes", "week03/version_1_1.md": "Your message to staff", "week01/success_measures.md": "Success measures, with today's figure"},
    4: {"week04/definitions.md": "What counts as using it", "crm/extensions/adoption/adoption.py": "Your sums", "week04/funnel.sql": "How far letters get", FOLDER: "Your follow-up list, version 1.2",
        "week04/findings.md": "What each person did", "week01/success_measures.md": "Success measures, after the trial", "week04/staff_guide.md": "Page for the team", "week04/handover.md": "Page for Sam"},
}
LINKS = {"repo_url": "Your repo on GitHub", "tool_url": "The vendor's tool, online", "crm_url": "Your CRM, online"}
WEEK_LINKS = {1: ("repo_url", "tool_url"), 2: ("repo_url", "crm_url"), 3: ("repo_url", "crm_url"), 4: ("repo_url", "crm_url")}
# Steps in the week guide that tick themselves: (week, step): what the learner did
AUTO_TICKS = {"interview": (1, 1), "tool_link": (1, 2), "crm_link": (2, 2)}
CHARACTERS = ["Luke Harmon", "Howard Bell, Treasurer", "Grace Liu", "Carla Mendes", "Ben Adeyemi", "Mercy Zimba", "Sam Pereira", "Course team"]
