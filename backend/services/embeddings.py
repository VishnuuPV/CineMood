from __future__ import annotations

import hashlib
import math

from backend.services.errors import ServiceUnavailable, UpstreamError
from backend.services.groq_client import GroqClient


def _normalise(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


class EmbeddingService:
    def embed(self, text: str) -> list[float]:
        try:
            return GroqClient().embed(text)
        except (ServiceUnavailable, UpstreamError):
            return self._local_embed(text)

    def _local_embed(self, text: str) -> list[float]:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            return self._hash_embed(text)
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        vector = model.encode(text).tolist()
        if len(vector) < 768:
            vector.extend([0.0] * (768 - len(vector)))
        return _normalise(vector[:768])

    def _hash_embed(self, text: str) -> list[float]:
        buckets = [0.0] * 768
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % 768
            sign = -1.0 if digest[2] % 2 else 1.0
            buckets[index] += sign
        return _normalise(buckets)

