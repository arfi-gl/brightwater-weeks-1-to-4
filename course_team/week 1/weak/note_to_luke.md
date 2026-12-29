# Findings

Hi Luke,

Following a comprehensive review of the FollowUp Assistant codebase, I have identified several critical issues relating to data integrity, prompt engineering and architectural robustness.

The `get_candidates` function has suboptimal filtering logic, and the LLM prompt lacks grounding, which leads to hallucinations. There are also potential SQL injection vulnerabilities and no CI/CD pipeline.

Regarding the letters, they should be fine to send as long as somebody reviews them first. I would recommend a human-in-the-loop process going forward.

Key recommendations:

- Refactor the codebase
- Improve the prompt
- Add tests
- Modernise the UI
- Fix the list

I am confident that these changes will transform your donor engagement. Please let me know if you have any questions.
