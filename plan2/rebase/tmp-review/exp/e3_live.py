"""E3: what escapes AnthropicProposer.propose (fake client, no network)."""
import httpx2
from analyst_iv.proposers import AnthropicProposer, ProposerError, Request

class Stream:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def get_final_message(self): raise httpx2.ReadError("peer closed connection mid-stream")

class Client:
    class beta:
        class messages:
            @staticmethod
            def stream(**body): return Stream()

req = Request(stage="draft", system="s", content=({"type": "text", "text": "t"},), schema={})
try:
    AnthropicProposer(client=Client()).propose(req)
except ProposerError as e:
    print("ProposerError:", e)
except Exception as e:
    print("ESCAPES RAW:", type(e).__module__, type(e).__name__, "-> is ProposerError:", isinstance(e, ProposerError))
