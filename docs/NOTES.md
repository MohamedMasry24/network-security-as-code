Q:Why run Batfish against a model instead of testing on the real devices? 

Ans:
1. Safety: you test a change before it touches any device, so a bad change can't cause an outage or open a hole while you're testing it.
2. Coverage: a ping tests one path at a time. Batfish checks every possible packet through the whole network at once.
3. Speed and automation: it only needs the config files, so it can run in a pipeline on every pull request, without a live network.