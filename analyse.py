"""Learn a byte-pair vocabulary without a tokenizer library."""

from collections import Counter
import json
from report import OUT, run, save

TRAIN = [
    "play played playing player replay replaying",
    "read reading reader readers reread",
    "walk walked walking walker",
    "write writing writer rewriting",
    "paint painted painter painting",
    "teach teacher teaching teachers",
    "code coding coder codebook",
    "readable reusable replayable readable",
    "learning learner learned learn",
] * 4
TEST = [
    "replaying the game",
    "unreadable",
    "codebooks",
    "a new learner!",
    "walking home",
    "ಕನ್ನಡ",
    "play 🎵",
]


def merge(ids, pair, symbol):
    out = []
    i = 0
    while i < len(ids):
        if tuple(ids[i : i + 2]) == pair:
            out.append(symbol)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


def learn(lines, budget):
    sequences = [list(s.encode()) for s in lines]
    rules = []
    for i in range(budget):
        counts = Counter(p for line in sequences for p in zip(line, line[1:]))
        if not counts:
            break
        pair = max(counts, key=lambda p: (counts[p], -p[0], -p[1]))
        rules.append(pair)
        sequences = [merge(seq, pair, 256 + i) for seq in sequences]
    return rules


def encode(text, rules):
    ids = list(text.encode())
    for j, pair in enumerate(rules):
        ids = merge(ids, pair, 256 + j)
    return ids


def vocabulary(rules):
    vocab = [bytes([i]) for i in range(256)]
    for a, b in rules:
        vocab.append(vocab[a] + vocab[b])
    return vocab


def main():
    runs = []
    for n in [0, 16, 48]:
        rules = learn(TRAIN, n)
        v = vocabulary(rules)
        ids = [encode(s, rules) for s in TEST]
        counts = list(map(len, ids))
        valid = sum(
            b"".join(v[j] for j in seq).decode() == s for s, seq in zip(TEST, ids)
        )
        examples = [
            [
                s,
                "  ·  ".join(
                    v[j].decode(errors="backslashreplace").replace(" ", "␣")
                    for j in seq
                ),
                str(len(seq)) + " tokens · IDs " + str(seq),
            ]
            for s, seq in zip(TEST, ids)
        ]
        runs.append(
            run(
                str(n) + " merges",
                [len(v), sum(counts), valid],
                "Tokens per unseen phrase",
                counts,
                ["Number of tokens"],
                [
                    "Replay",
                    "Unreadable",
                    "Codebooks",
                    "Learner",
                    "Walking",
                    "Kannada",
                    "Music",
                ],
                examples,
                "The base vocabulary covers all 256 bytes. A visible space is marked ␣. Escaped bytes combine to reconstruct unfamiliar scripts.",
            )
        )
    # Every smaller vocabulary is a prefix of this ordered list.
    (OUT / "rules.json").write_text(json.dumps(rules) + "\n")
    save(["Budget", "Vocabulary", "Tokens", "Restored"], runs)


if __name__ == "__main__":
    main()
