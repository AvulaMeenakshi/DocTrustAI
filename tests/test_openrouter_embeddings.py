from types import SimpleNamespace as NS
import pytest
from embeddings import OpenRouterEmbedder

class Fake:
    def __init__(self):
        self.embeddings = self
        self.calls = []
    def create(self, **kwargs):
        self.calls.append(kwargs)
        return NS(data=[NS(index=i, embedding=[float(i+1), 1.0]) for i in reversed(range(len(kwargs['input'])))])

def test_batch_order_and_cache():
    f = Fake(); e = OpenRouterEmbedder(f, batch_size=2)
    assert e.encode(['a','b','a','c']) == [[1,1],[2,1],[1,1],[1,1]]
    assert len(f.calls)==2
    assert f.calls[0]['model']=='openai/text-embedding-3-small'
    e.encode(['c','a']); assert len(f.calls)==2

def test_bad_response_fails_closed():
    f=Fake(); f.create=lambda **kw: NS(data=[])
    with pytest.raises(ValueError): OpenRouterEmbedder(f).encode(['a'])

def test_dimension_change_rejected():
    f=Fake(); e=OpenRouterEmbedder(f); e.encode(['a'])
    f.create=lambda **kw: NS(data=[NS(index=0,embedding=[1.0])])
    with pytest.raises(ValueError): e.encode(['b'])
