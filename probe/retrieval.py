"""Small BM25 retriever (standard library only), k1=1.5 and b=0.75."""
import math
import re
from collections import Counter

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return _TOKEN.findall(text.lower())


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs, self.k1, self.b = docs, k1, b
        self.tf = [Counter(tokenize(d["text"])) for d in docs]
        self.len = [sum(tf.values()) for tf in self.tf]
        self.avg = sum(self.len) / len(docs)
        df = Counter(w for tf in self.tf for w in tf)
        n = len(docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    def _score(self, query, i):
        tf, total = self.tf[i], 0.0
        norm = self.k1 * (1 - self.b + self.b * self.len[i] / self.avg)
        for w in query:
            if tf[w]:
                total += self.idf[w] * tf[w] * (self.k1 + 1) / (tf[w] + norm)
        return total

    def top(self, text, k):
        """Return the k best documents; ties keep index order."""
        q = tokenize(text)
        order = sorted(range(len(self.docs)), key=lambda i: (-self._score(q, i), i))
        return [self.docs[i] for i in order[:k]]
