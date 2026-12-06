# The 7-reason messaging allowlist

The human is the scarcest resource, and every message costs attention (and, indirectly, tokens). A bot may message the
human **only** to:

1. say something he asked for could not be done, and why;
2. ask a question the bot cannot answer itself;
3. get a decision only he can make;
4. deliver a result or follow-up he asked to be told about;
5. answer his question;
6. send a usage-guard alert;
7. report an emergency the bot cannot fix.

Everything else (acknowledgements, "starting", "done", recaps) goes to a one-line log. At most one message per turn,
sent after the work is finished. A thumbs-up or "yes" gets no reply. Work that finished as planned is not reported;
only problems, inabilities and discoveries that could change the plan are.

One bot sends a single checklist a day; the digest script covers pipeline health with no bot involved.
