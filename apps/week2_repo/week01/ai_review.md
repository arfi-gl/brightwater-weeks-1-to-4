# The AI's review

*Made up for this sample, to go with the sample defect log. It shows the mix of right, missed and wrong that learners usually have to sort out.*

**My prompt:** "Review this Python app for bugs. List each problem with its line, how serious it is and how to fix it."

**The reply, unedited:**

> I reviewed `app.py`. Overall it is well organised. I found these issues:
>
> 1. **High: SQL injection.** `find_donors` puts what people type into a database query, so an attacker could read or delete everything through the search box.
> 2. **High: "Do not contact" isn't used.** `do_not_contact` is loaded for every donor, but `get_candidates` never checks it. Skip donors where it is set.
> 3. **Medium: failed gifts are counted.** The lifetime total adds up every gift, whatever its `status`. Add `where status = 'posted'`.
> 4. **Medium: possible hallucination.** The prompt asks the model for a story about a child. Consider checking what it writes.
> 5. **Low: debug output.** `print("DRAFTING FOR", …)` writes donors' details to the log. Remove it.
>
> The check on when a donor was last contacted looks correct. The app handles errors sensibly and is suitable for production once these are fixed.
