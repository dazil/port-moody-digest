"""Plain-language summaries of council agendas and decisions, written by Claude.

The model only ever sees text the municipality itself published, must return a
verbatim supporting quote for every item, and its output is run through
digest.verify before anything is stored as publishable.
"""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import verify

PROMPT_VERSION = "2"

_CONTEXT = """You write for {name}, a public-interest digest of local government in \
{municipality}, {region}. Residents read it to find out what their council is doing without \
reading the agenda themselves. They are not specialists: say what a thing means in ordinary \
words (for example, explain that "first three readings" is an early approval step for a bylaw).

Accuracy matters more than anything else here. A wrong statement about what a council did or \
is about to do misleads residents and harms the people it names. So work only from the text you \
are given for each item, and never from memory or general knowledge of the city. If the text \
does not say something, leave it out. Copy numbers, dollar amounts, dates, addresses and names \
exactly as written. Do not name private individuals such as residents, applicants or delegation \
speakers; describe their role instead ("a resident", "the applicant"). Naming organizations, \
elected officials and City divisions is fine.

For every item, return one or two supporting quotes copied character for character from that \
item's own text. They are checked by a program against the source, and an item whose quotes \
do not match is discarded."""

_PREVIEW = _CONTEXT + """

You will receive the agenda items for one meeting. Describe each as what Council is being asked \
to consider or do. An agenda is a plan, not a result: do not say or imply that anything was \
approved, adopted, received or decided, even if the meeting date has passed. When you say what \
Council is asked to do, keep the verb the recommendation itself uses (adopt, receive, endorse, \
give readings) and explain it if needed; do not swap in a different one such as "approve".

For each item write a headline of at most twelve words that a resident would understand, and a \
summary of one to three sentences. When the item's text is thin (for example it only says a \
report will be received), say plainly what the report is about and stop; do not pad or guess at \
its contents. Rate importance as "high" for items that change what residents pay, what can be \
built, or what services they get; "low" for ceremonial and routine procedural items; and \
"medium" for the rest.

Also write an overview of two or three sentences naming the items on this agenda most likely to \
matter to residents."""

_DECISIONS = _CONTEXT + """

You will receive the City's own published highlights of decisions from one meeting, one entry \
per agenda item. For each entry, write one or two sentences saying what Council decided or \
heard, in plain language. Use the City's own outcome words (adopted, directed staff, received, \
and so on) only where the entry uses them, and do not add outcomes the entry does not state."""

_ITEM = {"type": "object", "additionalProperties": False,
         "required": ["key", "headline", "summary", "importance", "evidence"],
         "properties": {"key": {"type": "string"}, "headline": {"type": "string"},
                        "summary": {"type": "string"},
                        "importance": {"type": "string", "enum": ["high", "medium", "low"]},
                        "evidence": {"type": "array", "items": {"type": "string"}}}}
PREVIEW_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["overview", "items"],
                  "properties": {"overview": {"type": "string"},
                                 "items": {"type": "array", "items": _ITEM}}}
DECISION_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"],
                   "properties": {"items": {"type": "array", "items": {
                       "type": "object", "additionalProperties": False,
                       "required": ["key", "decision", "evidence"],
                       "properties": {"key": {"type": "string"}, "decision": {"type": "string"},
                                      "evidence": {"type": "array", "items": {"type": "string"}}}}}}}


class AIError(Exception):
    pass


def credentials_available(site: dict) -> bool:
    if site.get("ai", {}).get("backend", "claude-code") == "claude-code":
        return shutil.which("claude") is not None
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                or (Path.home() / ".config" / "anthropic").exists())


def input_hash(*parts) -> str:
    blob = json.dumps([PROMPT_VERSION, *parts], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def item_source(item: dict) -> str:
    """The text of one agenda item that a summary of it may draw on."""
    parts = [item["title"], item.get("description", "")]
    parts += ["Recommendation: " + r for r in item.get("recommendations", [])]
    parts += ["Attached document (title only): " + a["title"] for a in item.get("attachments", [])]
    return "\n".join(p for p in parts if p)


def is_substantive(item: dict) -> bool:
    """Skip pure section headings (Call to Order, New Business, ...)."""
    return bool(item.get("recommendations") or item.get("attachments")
                or len(item.get("description", "")) > 40)


class Summarizer:
    def __init__(self, site: dict, client=None):
        cfg = site.get("ai", {})
        self.model = cfg.get("model", "claude-opus-5-5")
        self.effort = cfg.get("effort", "medium")
        self.calls_left = cfg.get("max_calls_per_run", 40)
        self.site = site
        self.allowed = frozenset(site["municipality"].lower().split())
        # "claude-code": the Claude Code CLI under the login already on this machine.
        # "api": the Anthropic API with ANTHROPIC_API_KEY. A client passed in is always used.
        self.backend = "api" if client is not None else cfg.get("backend", "claude-code")
        if client is None and self.backend == "api":
            import anthropic
            client = anthropic.Anthropic()
        self.client = client

    def _call(self, system: str, user: str, schema: dict) -> tuple[dict, str]:
        if self.calls_left <= 0:
            raise AIError("call limit for this run reached")
        self.calls_left -= 1
        system = system.format(name=self.site["name"], municipality=self.site["municipality"],
                               region=self.site["region"])
        if self.backend == "claude-code":
            return self._call_claude_code(system, user, schema)
        return self._call_api(system, user, schema)

    def _call_claude_code(self, system: str, user: str, schema: dict) -> tuple[dict, str]:
        """One non-interactive Claude Code request: no tools, no project files, nothing saved."""
        command = ["claude", "-p", "--output-format", "json", "--model", self.model,
                   "--effort", self.effort, "--tools", "", "--strict-mcp-config",
                   "--no-session-persistence", "--system-prompt", system,
                   "--json-schema", json.dumps(schema)]
        with tempfile.TemporaryDirectory() as empty:      # so no CLAUDE.md or repo is in view
            try:
                done = subprocess.run(command, input=user, capture_output=True, text=True,
                                      timeout=900, cwd=empty)
            except subprocess.TimeoutExpired:
                raise AIError("claude timed out") from None
        try:
            reply = json.loads(done.stdout)
        except ValueError:
            raise AIError(f"claude exited {done.returncode}: {(done.stderr or done.stdout)[:300]}") from None
        if reply.get("is_error") or not isinstance(reply.get("structured_output"), dict):
            raise AIError(f"claude returned no result: {str(reply.get('result'))[:300]}")
        models = list(reply.get("modelUsage") or {})
        return reply["structured_output"], models[0] if models else self.model

    def _call_api(self, system: str, user: str, schema: dict) -> tuple[dict, str]:
        # Server-side fallback: if the model declines a request, the API reruns
        # it on a fallback model inside the same call.
        with self.client.beta.messages.stream(
            model=self.model,
            max_tokens=32000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": self.effort,
                           "format": {"type": "json_schema", "schema": schema}},
            system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": user}],
        ) as stream:
            message = stream.get_final_message()
        if message.stop_reason != "end_turn":
            raise AIError(f"model stopped with {message.stop_reason}")
        text = next((b.text for b in message.content if b.type == "text"), None)
        if text is None:
            raise AIError("no text in response")
        return json.loads(text), message.model

    # -- agenda preview -------------------------------------------------------
    def preview(self, meeting: dict, items: list[dict]) -> dict:
        subject = [i for i in items if is_substantive(i)]
        sources = {i["key"]: item_source(i) for i in subject}
        user = (f"Meeting: {meeting['name']}, {meeting['start'][:10]}\n\n"
                + "\n\n".join(f'<item key="{k}">\n{text}\n</item>' for k, text in sources.items()))
        data, model = self._call(_PREVIEW, user, PREVIEW_SCHEMA)

        out_items = {}
        for raw in data["items"]:
            key = raw["key"]
            if key not in sources or key in out_items:
                continue
            reasons = verify.check([raw["headline"], raw["summary"]], raw["evidence"], sources[key],
                                   self.allowed)
            out_items[key] = {"headline": raw["headline"], "summary": raw["summary"],
                              "importance": raw["importance"], "evidence": raw["evidence"],
                              "ok": not reasons, "rejected_for": reasons}
        # The overview may draw on any item, so it is checked against all of them.
        # It carries no quotes of its own; the items it mentions do.
        overview_reasons = [r for r in verify.check([data["overview"]], ["-" * verify.MIN_QUOTE_CHARS],
                                                    "-" * verify.MIN_QUOTE_CHARS + "\n"
                                                    + "\n".join(sources.values()), self.allowed)]
        return {"model": model, "prompt_version": PROMPT_VERSION, "overview": data["overview"],
                "overview_ok": not overview_reasons, "overview_rejected_for": overview_reasons,
                "items": out_items}

    # -- decisions --------------------------------------------------------------
    def decisions(self, meeting: dict, highlights: dict[str, dict]) -> dict:
        user = (f"Meeting: {meeting['name']}, {meeting['start'][:10]}\n\n"
                + "\n\n".join(f'<entry key="{k}">\n{h["text"]}\n</entry>'
                              for k, h in highlights.items()))
        data, model = self._call(_DECISIONS, user, DECISION_SCHEMA)
        out = {}
        for raw in data["items"]:
            key = raw["key"]
            if key not in highlights or key in out:
                continue
            reasons = verify.check([raw["decision"]], raw["evidence"], highlights[key]["text"],
                                   self.allowed)
            out[key] = {"decision": raw["decision"], "evidence": raw["evidence"],
                        "ok": not reasons, "rejected_for": reasons}
        return {"model": model, "prompt_version": PROMPT_VERSION, "items": out}
