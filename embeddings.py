"""OpenRouter embeddings; in-memory cache scoped to one model/client."""
import os
import math
from pathlib import Path

class OpenRouterEmbedder:
    name = 'openrouter'
    def __init__(self, client=None, model=None, batch_size=32):
        if client is None:
            from dotenv import load_dotenv
            from openai import OpenAI
            load_dotenv(Path(__file__).parent / '.env')
            key = os.getenv('OPENROUTER_API_KEY')
            if not key:
                raise RuntimeError('Set OPENROUTER_API_KEY in .env')
            client = OpenAI(api_key=key, base_url='https://openrouter.ai/api/v1', timeout=30, max_retries=2)
        self.client = client
        self.model = model or os.getenv('OPENROUTER_EMBEDDING_MODEL') or 'openai/text-embedding-3-small'
        if batch_size < 1:
            raise ValueError('batch_size must be positive')
        self.batch_size = batch_size
        self.cache = {}
        self.dim = None

    def encode(self, texts):
        texts = list(texts)
        missing = list(dict.fromkeys(t for t in texts if t not in self.cache))
        for start in range(0, len(missing), self.batch_size):
            batch = missing[start:start+self.batch_size]
            response = self.client.embeddings.create(model=self.model, input=batch, encoding_format='float')
            rows = sorted(response.data, key=lambda x: x.index)
            if [r.index for r in rows] != list(range(len(batch))):
                raise ValueError('Invalid embedding response indices')
            vectors = [list(r.embedding) for r in rows]
            dim = self.dim or len(vectors[0])
            if not dim or any(len(v) != dim or not all(math.isfinite(x) for x in v) or not any(v) for v in vectors):
                raise ValueError('Invalid embedding vectors')
            self.dim = dim
            self.cache.update(zip(batch, vectors))
        return [list(self.cache[t]) for t in texts]
