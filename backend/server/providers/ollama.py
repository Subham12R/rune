
import time

from langchain_ollama import ChatOllama
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from server.providers.base import RuneReply, Usage

class OllamaProvider:
    name = "ollama"

    def __init__(self, model: str = "mimo-v2.6:9b", output_format: str | dict | None = None, reasoning: bool | None = None):

        self.model = model
        self.output_format = output_format
        self.reasoning = reasoning 

        self.llm = ChatOllama(
            model=model,
            validate_model_on_init=True,
            temperature=0,
            reasoning=reasoning,
            format=output_format,
        )

        
    def invoke(self, prompt: str) -> RuneReply:
        start = time.perf_counter()
        msg = self.llm.invoke(prompt)
        latency = (time.perf_counter() - start) * 1000

        usage_metadata = msg.usage_metadata or {}
        usage = Usage(
            input_tokens=usage_metadata.get('input_tokens'),
            output_tokens=usage_metadata.get('output_tokens'),
        )
        return RuneReply(
            text = msg.content.strip(),
            provider=self.name,
            model=self.model,
            usage=usage,
            latency_ms=latency,
            extras=dict(msg.response_metadata),
        )
if __name__ == "__main__":

    console = Console()
    provider = OllamaProvider()


    while True:
        prompt = console.input("[bold cyan] Ask: [/]")
        if prompt.strip() in {"exit", "quit"}:
            break
            
        with console.status("thinking ..."):
            reply = provider.invoke(prompt)

        console.print(Panel(Markdown(reply.text), title=f"Rune - {reply.model}", border_style="yellow"))

        tps = reply.extras["eval_count"] / (reply.extras["eval_duration"]/1e9)
        console.print(
            f"[dim]{reply.usage.input_tokens} In | {reply.usage.output_tokens} Out"
            f"{reply.latency_ms / 1000: .1f}s | {tps: .1f} tok/s[/]\n "
        )