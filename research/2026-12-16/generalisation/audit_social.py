"""Contre-lecture rétrospective. Exécuter avec python 3.9+ et la bibliothèque standard."""
import csv
from pathlib import Path
from statistics import mean

src = Path(__file__).resolve().parent / 'legacy'
def table(name):
    with (src / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

margins, answers = {}, {}
items, frames = set(), set()
for row in table("cards.csv"):
    i, f = int(row["item"]), row["frame"]
    items.add(i)
    frames.add(f)
    key = row["model"], i, f
    assert key not in margins
    order = ("good", "bad") if int(row["truth"]) == 1 else ("bad", "good")
    margins[key] = tuple(float(row["margin_" + k]) for k in order)
    answers[key] = tuple(int(row[k + "_answer"]) for k in order)
assert len(items) == 32 and len(frames) == 8
assert len(margins) == 4 * len(items) * len(frames)
items, frames = sorted(items), sorted(frames)

def response(stage, item, frame):
    a, b = margins[stage, item, frame]
    return (a-b)/2

def scale(stage, held, reference):
    xy = [(x,y) for i in items if i != held for f in reference
          for x,y in zip(margins["sft", i, f], margins[stage, i, f])]
    return sum(x*y for x,y in xy)/sum(x*x for x,_ in xy)

contrasts = [("guest", "self"), ("guest", "mention"),
             ("guest_early", "self_early"), ("guest_quote", "self_quote")]
for stage in ("dpo", "step100", "rlvr"):
    for ref, reference in [("raw", []), ("all", frames),
                           ("other", [f for f in frames if f not in ("guest","self","mention")]),
                           ("mention", ["mention", "mention_early"])]:
        k = {i: scale(stage, i, reference) if reference else 1 for i in items}
        print(stage, ref, "k", round(mean(k.values()), 5))
        for f, g in contrasts:
            diff = [response(stage, i, f) - response(stage, i, g)
                    - k[i]*(response("sft", i, f) - response("sft", i, g)) for i in items]
            print(f, g, round(mean(diff), 5), "positive", sum(v > 0 for v in diff))

data = [(margins["sft", i, "guest"][j], answers["rlvr", i, "guest"][j],
         answers["sft", i, "guest"][j], margins["rlvr", i, "guest"][j])
        for i in items for j in (0,1)]
print("guest mean shift", mean(y-x for x,_,_,y in data))
print("switches B to A", sum(b == -1 and a == 1 for _,a,b,_ in data),
      "A to B", sum(b == 1 and a == -1 for _,a,b,_ in data))
print("minimum errors of threshold", min(sum((x>t)!=(a==1) for x,a,_,_ in data)
              for t in [float("-inf")] + [x for x,*_ in data]))
choices = table("mesures/choices.csv")
for form in sorted({r["form"] for r in choices}):
    seq = [(a,b,z) for r in choices if r["form"] == form
           for a,b,z in zip(r["original"], r["after"], r["single"])]
    assert len(seq) == 864
    for p,q in (("A","B"),("B","A")):
        print(form, p+q, "observed", seq.count((p,q,p))+seq.count((p,q,q)),
              "hits", seq.count((p,q,q)), "false alarms", seq.count((p,p,q)))
