import os, socket, sys, tempfile
for n in [n for n in os.environ if n.startswith("ANTHROPIC_") or n.lower().endswith("_proxy")]:
    del os.environ[n]
home = tempfile.mkdtemp(dir=sys.argv[1]); os.environ["HOME"] = home; os.environ["XDG_CONFIG_HOME"] = home
def refuse(self, *a, **k): raise AssertionError(f"network touched: {a[-1:]!r}")
socket.socket.connect = refuse; socket.socket.connect_ex = refuse; socket.socket.sendto = refuse
socket.getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(AssertionError("dns touched"))
import httpx2
from analyst_iv.proposers import AnthropicProposer, ProposerError, Request, text_block
R = Request(stage="draft", system="s", content=(text_block("x"),), schema={"type": "object"})

# E4: the real SDK, no credentials, no network
try: AnthropicProposer(model="claude-opus-5-5").propose(R)
except ProposerError as e: print("E4 no credentials ->", type(e).__name__, "|", e)
except BaseException as e: print("E4 other ->", type(e).__name__, e)

# E5: a transport error while the answer arrives (fake client: the SDK's own wrapping is not involved)
class Stream:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def get_final_message(self): raise httpx2.ReadError("connection reset while reading")
class Msgs:
    @staticmethod
    def stream(**_): return Stream()
class Client:
    class beta: messages = Msgs
try: AnthropicProposer(client=Client()).propose(R)
except ProposerError as e: print("E5 transport error -> ProposerError:", e)
except BaseException as e: print("E5 transport error -> RAW", type(e).__module__ + "." + type(e).__name__, "|", e)
print("httpx2.TransportError is the base of ReadError:", issubclass(httpx2.ReadError, httpx2.TransportError))
