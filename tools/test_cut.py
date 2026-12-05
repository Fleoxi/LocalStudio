from cut import plan, retime

W = [{"text": "a", "start": 1.0, "end": 1.4}, {"text": "b", "start": 1.5, "end": 2.0},
     {"text": "c", "start": 5.0, "end": 5.5}]

edl = plan(W, "x.mp4", gap=0.7, pad=0.1)
assert [(s["start"], s["end"], s["text"]) for s in edl] == [(0.9, 2.1, "a b"), (4.9, 5.6, "c")], edl

words = retime(edl)
# block 1 lasts 1.2 s, so "c" lands at 1.2 + (5.0 - 4.9)
assert [(w["text"], w["start"]) for w in words] == [("a", 0.1), ("b", 0.6), ("c", 1.3)], words
assert plan([], "x.mp4") == []
print("ok")
