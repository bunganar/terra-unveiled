---
name: "grill-me"
description: "Use when the user says grill me or wants a plan, strategy or design stress-tested, and always before any EA or trading system goes live on a real-money account or is run with a live flag."
---

# Grill me

Adapted from the grilling skill in github.com/mattpocock/skills by Matt Pocock (MIT license).

## Pre-live gate

Before any EA, bot or trading system is put on a real-money account, or run with a live flag such as `--live`, run this interview first without waiting to be asked. Say in one line that this is the pre-live check, then start round one. Keep it focused on what can lose money: position sizing and max loss, stop and kill-switch behaviour, broker and symbol assumptions (spread, slippage, stop level, lot step, filling mode), what happens on disconnect or restart, and what evidence (backtest, forward test, demo run) supports going live.

Do not start the interview unprompted in any other situation; offer it instead. If the user says to skip the pre-live check, name in one line the biggest unanswered risk and then proceed as they asked.

## The interview

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask now without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like this:

```
Q1 - <question title>: <question body, may include multiple choices>

-> <your recommended answer>

---

Q2 - <question title>: <question body>

-> <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a later round, not this one.

Finding facts is your job, never the user's. When a frontier question needs a fact you can look up (files, documentation, the web, tools), look it up yourself; don't ask the user for anything you could find. Don't block on it: only the questions that depend on that fact wait; ask the rest of the frontier now. The decisions are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.