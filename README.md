# Tokenization · Building a Vocabulary

## How can a tokenizer read a word it has never seen?

Saving every word in a dictionary makes a new spelling a problem. Saving every byte makes sentences long. Byte-pair encoding learns which neighbouring pieces are worth keeping together.

Try “replaying” and then Kannada. Familiar English pieces get shorter. Every byte of the unfamiliar word still survives.

## What data is available?

Nine short English lines about reading, playing and other activities, repeated four times. Seven separate probes include new spellings, a Kannada word and an emoji.

[Source or background reading — Byte-pair encoding paper](https://aclanthology.org/P16-1162/)

## How the experiment works

1. Start with the 256 possible byte values. A word can always be written as a sequence of these IDs.
2. Count adjacent pairs within each line. Merge the most common pair everywhere it appears, from left to right.
3. Apply the rules in learned order to each probe. Join the stored bytes and check for an exact match.

A merge creates one new ID. If two pairs occur equally often, the smaller pair of IDs wins, which makes repeated runs deterministic. A merged piece can take part in later merges.

The decoder stores bytes, so a partial Kannada character may appear as an escaped byte in the inspection panel. Decode after joining the pieces. Decoding pieces independently can destroy a multi-byte character.

## Run the code

Start with [analyse.py](analyse.py). The entry point builds the experiment, scores each setting and sends the measurements to [report.py](report.py). [Tests](test_analysis.py) check the method and the saved evidence offline.

The experiment runs offline after dependency installation. The recorded run used Python 3.14. Hardware and numerical libraries can change training results slightly.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analyse.py
python -m unittest -v
```

## How to read the results

- **Vocabulary** — The 256 initial bytes plus learned merges.
- **Tokens** — Total IDs emitted across all seven phrases. Fewer is shorter.
- **Restored** — Number of phrases recovered byte for byte.

| Budget | Vocabulary | Tokens | Restored |
| --- | --- | --- | --- |
| 0 merges | 256 | 87 | 7 |
| 16 merges | 272 | 68 | 7 |
| 48 merges | 304 | 55 | 7 |

**48 merges reduced 87 input bytes to 55 tokens across seven probes.** All seven phrases round-tripped exactly. Shorter sequences cost more vocabulary entries, and the savings depend on which patterns the training text contains.

![Tokens per unseen phrase](results/view-2.png)

The base vocabulary covers all 256 bytes. A visible space is marked ␣. Escaped bytes combine to reconstruct unfamiliar scripts.

Compare figures — [0 merges](results/view-0.png) · [16 merges](results/view-1.png) · [48 merges](results/view-2.png)

### Two examples at budget 48 merges

**replaying the game**  
r  ·  e  ·  play  ·  ing␣  ·  t  ·  h  ·  e␣  ·  g  ·  a  ·  m  ·  e  
11 tokens · IDs [114, 101, 263, 265, 116, 104, 292, 103, 97, 109, 101]

**unreadable**  
u  ·  n  ·  read  ·  able  
4 tokens · IDs [117, 110, 293, 285]

[Full measurements](results/comparison.csv) · [Summary](results/summary.json) · [Examples, chart data and available training traces](results/evidence.json)

[Ordered merge rules](results/rules.json) make the tokenizer portable. Start with UTF-8 bytes. At step i, replace each non-overlapping occurrence of the listed pair by ID 256 + i. Stop after the selected number of merges.

## Limits

This is a small constructed corpus. Restoring bytes proves reversibility, not language understanding.
