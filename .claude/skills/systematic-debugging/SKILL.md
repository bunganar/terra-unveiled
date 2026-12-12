---
name: "systematic-debugging"
description: "Use when hitting any bug, compile error, failed backtest or unexpected EA/code behaviour, before proposing a fix: find the root cause first."
---

# Systematic Debugging

Adapted (condensed to a single file) from the systematic-debugging skill in github.com/obra/superpowers by Jesse Vincent (MIT license).

**Core principle:** always find the root cause before attempting fixes. Symptom fixes are failure.

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

Use this especially when a quick fix seems obvious, when a previous fix didn't work, or when under time pressure. Simple bugs have root causes too.

## Phase 1: Root cause investigation

Before attempting any fix:

1. **Read error messages carefully.** Full text, line numbers, error codes. For MT4/MT5: the MetaEditor compile output, the Experts tab, the Journal tab, and `GetLastError()` / trade server return codes.
2. **Reproduce consistently.** Exact steps, symbol, timeframe, date range, tester model, inputs. If it can't be reproduced, gather more data - don't guess.
3. **Check recent changes.** What changed in the code, inputs, broker, account type, symbol spec, terminal build?
4. **Gather evidence at each boundary.** In a multi-part system (signal -> filter -> sizing -> order send -> trade management; or feed -> EA -> broker), log what goes in and out of each part, run once, and see where it breaks before touching anything.
5. **Trace the data flow backward.** Where does the bad value originate? What called this with the bad value? Fix at the source, not at the symptom.

## Phase 2: Pattern analysis

1. Find similar code that works.
2. If following a reference implementation or docs, read it completely - don't skim.
3. List every difference between working and broken, however small.
4. Understand the dependencies: settings, environment, assumptions (digits, point size, lot step, stop level, filling mode, hedging vs netting).

## Phase 3: Hypothesis and testing

1. State one hypothesis: "I think X is the root cause because Y."
2. Test it with the smallest possible change. One variable at a time.
3. Worked -> Phase 4. Didn't -> form a new hypothesis; do not stack more fixes on top.
4. If you don't know, say "I don't understand X" and research or ask.

## Phase 4: Implementation

1. Create the simplest possible reproduction first (a test, a script, or a fixed Strategy Tester run).
2. Implement a single fix for the root cause. No "while I'm here" changes.
3. Verify: the reproduction now passes, nothing else broke, the issue is actually resolved. Don't claim success without having seen the evidence; if you cannot run it yourself, say exactly what the user should run and what result confirms the fix.
4. If the fix doesn't work: stop and count. Fewer than 3 attempts -> back to Phase 1 with the new information.
5. **3 or more failed fixes -> question the architecture.** Each fix revealing a new problem elsewhere means the design is wrong, not the hypothesis. Discuss with the user before trying another fix.

## Red flags - stop and return to Phase 1

- "Quick fix for now, investigate later"
- "Just try changing X and see"
- Several changes at once
- "It's probably X, let me fix that"
- Listing fixes without having investigated
- "One more fix attempt" after two have failed

## When there is no root cause

If the issue really is environmental, timing-dependent or external (broker requotes, feed gaps, slippage): say what was investigated, add appropriate handling (retry, timeout, clear error message) and add logging for next time. Most "no root cause" cases are incomplete investigation.

| Phase | Activities | Done when |
|---|---|---|
| 1. Root cause | Read errors, reproduce, check changes, gather evidence | You understand what and why |
| 2. Pattern | Find working examples, compare | Differences identified |
| 3. Hypothesis | One theory, minimal test | Confirmed, or a new hypothesis |
| 4. Implementation | Reproduction, single fix, verify | Bug resolved and verified |