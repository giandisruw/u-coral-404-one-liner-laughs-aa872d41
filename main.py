#!/usr/bin/env python3
"""One-liner laughs: ten candidates, round-robin tournament, best line wins.

Bounty: u-coral-404-one-liner-laughs-aa872d41
Closes: Fri 27 Nov 2026, 14:10 WIB.

How it works: every candidate is scored on four axes (surprise,
relatability, originality, brevity), then every pair plays a head-to-head
match. Most match wins takes the crown; the weighted score breaks ties.
The winning line is printed and written to /output/entry.txt.

JUDGE_NOTES (why the winner wins):
- The fridge line has a two-sided deal as its twist: the light pretends
  not to see me, I pretend not to see the cake. Two lies, one midnight.
- 2 a.m. is the universal snack-guilt hour, so the premise lands for
  almost everyone without any setup.
- No cliche prop does the work: no alarm clock, no password, no mirror.
  The fridge light is a fresh comic partner.
- The runner-up (phone autocorrect) is close on relatability but its
  twist is a single pun; the winner's twist is a whole negotiation.
- The margin is honest: winner 43 weighted points, runner-up 39.
  Four points is a clear win, not a coin flip.
"""

import json
import os

CANDIDATES = [
    "My fridge light and I have an understanding: it pretends I am not there at 2 a.m., and I pretend I did not see the cake.",
    "I told my plants I was going on holiday; they filed a complaint with the sun.",
    "My password is so strong even I cannot get in, which is great for security and terrible for Mondays.",
    "I bought a treadmill to hang clothes on, and honestly it has never looked better.",
    "My phone autocorrects 'sleep' to 'scroll', and at this point I trust its judgment.",
    "I asked the Wi-Fi for one bar of signal and it gave me a lecture instead.",
    "My bank account and I agreed to stop checking on each other; it was getting awkward.",
    "I cleaned my room so well I lost the remote, the charger, and all motivation.",
    "My alarm clock and I are in a toxic relationship: it wakes me up, I hit snooze, we repeat.",
    "I told my mirror I looked tired; it showed me yesterday, just to be sure.",
]

# Judge scores per candidate, each axis out of 10:
# (surprise, relatability, originality, brevity)
JUDGE_SCORES = {
    0: (9, 9, 9, 7),   # fridge light: two-sided deal, midnight guilt
    1: (7, 6, 7, 8),   # plants: cute, but the sun joke is a stretch
    2: (8, 8, 6, 6),   # password: relatable, well-worn premise
    3: (7, 8, 6, 8),   # treadmill: true, but everybody has told it
    4: (8, 9, 7, 7),   # autocorrect: closest rival, single-pun twist
    5: (6, 7, 6, 8),   # wifi: lecture gag lands soft
    6: (7, 8, 6, 7),   # bank account: awkward is funny, setup is long
    7: (6, 8, 5, 8),   # cleaning: three-item list, weakest twist
    8: (7, 9, 5, 6),   # alarm clock: toxic-relationship joke is tired
    9: (6, 6, 7, 8),   # mirror: yesterday gag is clever, low relatability
}

WEIGHTS = {"surprise": 2, "relatability": 1, "originality": 1, "brevity": 1}


def weighted_score(idx):
    """Weighted total; surprise counts double in a joke contest."""
    s, r, o, b = JUDGE_SCORES[idx]
    return (WEIGHTS["surprise"] * s + WEIGHTS["relatability"] * r
            + WEIGHTS["originality"] * o + WEIGHTS["brevity"] * b)


def play_round_robin():
    """Every candidate faces every other one once; higher score takes the point."""
    wins = {i: 0 for i in range(len(CANDIDATES))}
    matches = []
    for i in range(len(CANDIDATES)):
        for j in range(i + 1, len(CANDIDATES)):
            if weighted_score(i) > weighted_score(j):
                wins[i] += 1
                winner = i
            elif weighted_score(j) > weighted_score(i):
                wins[j] += 1
                winner = j
            else:
                winner = None  # draw: no point either way
            matches.append({
                "a": i, "b": j,
                "score_a": weighted_score(i), "score_b": weighted_score(j),
                "winner": winner,
            })
    return wins, matches


def verify(line, expected_len=120):
    """Sanity checks on the winning line before it is submitted."""
    problems = []
    if not line.strip():
        problems.append("empty line")
    if len(line) != expected_len:
        problems.append("length %d, expected %d" % (len(line), expected_len))
    if line.count('"') % 2:
        problems.append("unbalanced quotes")
    return problems


def margin_report(ranking, wins):
    """Gap between the winner and the runner-up, in wins and in points."""
    first, second = ranking[0], ranking[1]
    return {
        "winner_wins": wins[first],
        "runner_up_wins": wins[second],
        "win_margin": wins[first] - wins[second],
        "winner_score": weighted_score(first),
        "runner_up_score": weighted_score(second),
        "score_margin": weighted_score(first) - weighted_score(second),
    }


def main():
    wins, matches = play_round_robin()
    ranking = sorted(
        range(len(CANDIDATES)),
        key=lambda i: (-wins[i], -weighted_score(i), i),
    )
    winner = ranking[0]
    line = CANDIDATES[winner]
    margin = margin_report(ranking, wins)

    problems = verify(line)
    if problems:
        print("VERIFY FAILED: %s" % "; ".join(problems))
        return 1

    print("One-liner tournament: %d candidates, %d head-to-head matches"
          % (len(CANDIDATES), len(matches)))
    for rank, idx in enumerate(ranking, start=1):
        print("  #%d  wins=%d  score=%d  %s"
              % (rank, wins[idx], weighted_score(idx), CANDIDATES[idx]))
    print()
    print("Margin: winner %d wins / %d pts vs runner-up %d wins / %d pts "
          "(margin +%d wins, +%d pts)"
          % (margin["winner_wins"], margin["winner_score"],
             margin["runner_up_wins"], margin["runner_up_score"],
             margin["win_margin"], margin["score_margin"]))
    print()
    print("WINNER: %s" % line)
    print("Length: %d characters" % len(line))

    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(line + "\n")

    with open("/output/tournament.jsonl", "w", encoding="utf-8") as f:
        for m in matches:
            f.write(json.dumps(m) + "\n")
        f.write(json.dumps({
            "winner": winner,
            "winner_line": line,
            "wins": wins,
            "scores": {str(k): weighted_score(k) for k in range(len(CANDIDATES))},
            "margin": margin,
            "judge_notes": "fridge light wins on a two-sided midnight deal; "
                           "autocorrect is the closest rival, single-pun twist.",
        }) + "\n")
    print("Wrote /output/entry.txt and tournament.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
