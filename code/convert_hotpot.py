"""Convert the HotpotQA dev distractor file from Hugging Face (parquet) to the original JSON format.

Source: https://huggingface.co/datasets/hotpotqa/hotpot_qa (config "distractor", file
validation-00000-of-00001.parquet), licence CC BY-SA 4.0. The original link in the HotpotQA
README (curtis.ml.cmu.edu) was not reachable on 3 December 2026.

  pip install pyarrow
  python convert_hotpot.py validation-00000-of-00001.parquet data/hotpot_dev_distractor_v1.json
"""
import json
import sys

import pyarrow.parquet as pq

rows = pq.read_table(sys.argv[1]).to_pylist()
out = [{"_id": r["id"], "question": r["question"], "answer": r["answer"], "type": r["type"], "level": r["level"],
        "supporting_facts": [[t, i] for t, i in zip(r["supporting_facts"]["title"], r["supporting_facts"]["sent_id"])],
        "context": [[t, list(s)] for t, s in zip(r["context"]["title"], r["context"]["sentences"])]} for r in rows]
json.dump(out, open(sys.argv[2], "w"))
print(f"{len(out)} questions -> {sys.argv[2]}")
