"""Plain-English explanation generator for compliance risk decisions.

Both functions ask the configured language model (`argus.models`) and fall back to fixed text
when no model is configured or the call fails. `explain_decision` reports which one wrote the
explanation, so a report never passes the fallback text off as model output.

The analyst explanation is built in two steps that the study's baseline (`argus.study`) reuses:
`analyst_request` writes the prompt and its fallback text, and `request_explanation` sends it and
records the call.
"""

import time
from dataclasses import dataclass
from typing import Any, Literal

from argus.models import get_chat_model
from argus.utils.structured_logger import get_logger

logger = get_logger("tool.explain_decision")

# The analyst explanation's length and sampling, for a model that takes them (`ChatModel.limits`).
MAX_TOKENS = 250
TEMPERATURE = 0.2
MAX_DISPLAY_FINDINGS = 5

SANCTIONS_TEXT = {
    "potential_match": "potential match, not yet confirmed or cleared by a person",
    "no_match": "no match found",
    "not_run": "did not run; the case cannot be cleared without it",
}


# Why an explanation fell back: `unavailable`, no model is configured; `call`, the request failed;
# `empty`, the model answered with nothing.
ErrorKind = Literal["unavailable", "call", "empty"]


@dataclass(frozen=True)
class AnalystRequest:
    """The analyst explanation's prompt, and the fixed text used when no model answers."""

    prompt: str
    fallback: str


@dataclass(frozen=True)
class ExplanationCall:
    """One attempt at the analyst explanation, as sent and as answered."""

    text: str
    source: Literal["model", "fallback"]
    # The exact Chat Completions arguments sent; None when no model is configured.
    request: dict | None = None
    response_model: str | None = None
    response_id: str | None = None
    usage: dict | None = None
    latency_seconds: float | None = None
    error_kind: ErrorKind | None = None
    error: str | None = None


def analyst_request(
    entity: dict,
    risk_summary: dict,
    dimension_scores: dict,
    key_findings: list,
    regulatory_triggers: list,
) -> AnalystRequest:
    """The prompt the Compliance agent sends for a case, and its fallback text."""
    entity_label = (
        f"{entity.get('name')} ({entity.get('type')}, jurisdiction: {entity.get('jurisdiction')})"
    )
    findings_text = (
        "\n".join(f"- {finding}" for finding in key_findings[:MAX_DISPLAY_FINDINGS])
        or "- No material findings"
    )
    prompt = analyst_prompt(
        entity_label, risk_summary, dimension_scores, findings_text, regulatory_triggers
    )
    fallback = _fallback_explanation(
        risk_summary.get("overall_risk_tier", "UNKNOWN"),
        key_findings,
        risk_summary.get("tier_basis") == "sanctions_match",
        risk_summary.get("edd_required", False),
    )
    return AnalystRequest(prompt, fallback)


def analyst_prompt(
    entity_label: str,
    risk_summary: dict,
    dimension_scores: dict,
    findings_text: str,
    regulatory_triggers: list,
) -> str:
    """Render the shared analyst instructions, decision and regulatory passages."""
    tier = risk_summary.get("overall_risk_tier", "UNKNOWN")
    score = risk_summary.get("overall_risk_score", 0)
    held = risk_summary.get("tier_basis") == "sanctions_match"
    tier_basis = (
        "a potential sanctions match, which holds the case whatever the score"
        if held
        else "the score band"
    )
    sanctions = SANCTIONS_TEXT.get(risk_summary.get("sanctions_screening", ""), "not reported")
    edd = risk_summary.get("edd_required", False)

    regs_text = (
        "\n".join(f"- {trigger.get('rule', '')[:100]}" for trigger in regulatory_triggers[:3])
        or "- No regulatory triggers"
    )

    dim = dimension_scores or {}
    dim_text = "\n".join(
        [
            f"- Identity: {dim.get('identity', {}).get('score', 0)}/100",
            f"- Screening: {dim.get('screening', {}).get('score', 0)}/100",
            f"- Corporate/UBO: {dim.get('corporate_ubo', {}).get('score', 0)}/100",
            f"- Transaction: {dim.get('transaction', {}).get('score', 0)}/100",
            f"- Regulatory: {dim.get('regulatory', {}).get('score', 0)}/100",
        ]
    )

    return f"""You are a senior KYC compliance analyst writing a risk assessment note.

Entity: {entity_label}
Risk Score: {score}/100
Risk Tier: {tier}
Tier set by: {tier_basis}
Sanctions screening: {sanctions}
Enhanced due diligence: {"required (PEP match), whatever the tier" if edd else "not required by a rule"}

Key findings identified:
{findings_text}

Regulatory rules triggered:
{regs_text}

Dimension risk scores (0=low risk, 100=high risk):
{dim_text}

Write exactly 3 to 5 sentences explaining WHY this entity received a {tier} risk rating.
Rules:
- Use plain English. Assume the reader is a bank manager, not a lawyer.
- Reference specific findings.
- If the tier was set by a sanctions match, say so, and say that a person must confirm or clear
  the match before anything else happens.
- If sanctions screening did not run, say that the case cannot be cleared until it has.
- If enhanced due diligence is required, say so; a PEP match alone does not make the case high
  risk, but it does require those measures before onboarding.
- Reference specific regulations by name when present.
- Do NOT use bullet points or numbered lists.
- Do NOT start with 'The entity'.
- Be direct and professional."""


def _error(exc: Exception) -> str:
    return f"{type(exc).__name__}: {exc}"


def _usage(response: object) -> dict | None:
    usage = getattr(response, "usage", None)
    if usage is None:
        return None
    dump = getattr(usage, "model_dump", None)
    return dump(exclude_none=True) if dump else dict(vars(usage))


def _fallback(analyst: AnalystRequest, kind: ErrorKind, error: str, **call: Any) -> ExplanationCall:
    logger.warning("tool.fallback", extra={"tool": "explain_decision", "reason": error})
    return ExplanationCall(analyst.fallback, "fallback", error_kind=kind, error=error, **call)


async def request_explanation(
    request: AnalystRequest, client_retries: int | None = None
) -> ExplanationCall:
    """Send the analyst prompt to the configured model; fall back, labelled, if it fails.

    The OpenAI client retries some failures on its own. `client_retries` overrides that count:
    the study passes 0, so that every request sent is an attempt it records.
    """
    try:
        chat = get_chat_model()
    except Exception as exc:  # noqa: BLE001 - no usable model configuration: nothing is sent
        return _fallback(request, "unavailable", _error(exc))
    client = chat.client
    if client_retries is not None:
        client = client.with_options(max_retries=client_retries)
    body = {
        "model": chat.model,
        "messages": [{"role": "user", "content": request.prompt}],
        **chat.limits(max_tokens=MAX_TOKENS, temperature=TEMPERATURE),
    }
    started = time.perf_counter()
    try:
        response = await client.chat.completions.create(**body)
    except Exception as exc:  # noqa: BLE001 - any model failure falls back, labelled as such
        latency = round(time.perf_counter() - started, 3)
        return _fallback(request, "call", _error(exc), request=body, latency_seconds=latency)
    call: dict[str, Any] = {
        "request": body,
        "response_model": getattr(response, "model", None),
        "response_id": getattr(response, "id", None),
        "usage": _usage(response),
        "latency_seconds": round(time.perf_counter() - started, 3),
    }
    text = (response.choices[0].message.content or "").strip()
    if not text:
        return _fallback(request, "empty", "empty reply", **call)
    return ExplanationCall(text, "model", **call)


async def explain_decision(
    entity: dict,
    risk_summary: dict,
    dimension_scores: dict,
    key_findings: list,
    regulatory_triggers: list,
) -> dict:
    """Return `{"text": ..., "source": "model" | "fallback"}`."""
    request = analyst_request(
        entity, risk_summary, dimension_scores, key_findings, regulatory_triggers
    )
    call = await request_explanation(request)
    return {"text": call.text, "source": call.source}


def _fallback_explanation(tier: str, findings: list, held: bool = False, edd: bool = False) -> str:
    if held:
        return (
            f"This case is held at {tier} because screening found a potential sanctions match; "
            "sanctions are not weighed against other risk, so the score does not lower the tier. "
            "A compliance officer must confirm or clear the match before any onboarding decision."
        )
    if not findings:
        return f"This case was assessed as {tier} risk based on the combined screening and compliance analysis."
    primary_finding = findings[0]
    edd_note = (
        "Because of the PEP match, enhanced due diligence is required before onboarding "
        "whatever the tier. "
        if edd
        else ""
    )
    return (
        f"This case was assessed as {tier} risk primarily because {primary_finding.lower()}. "
        "The final recommendation combines screening, ownership, transaction, and regulatory signals. "
        f"{edd_note}A reviewer should confirm the findings before making an onboarding decision."
    )


async def explain_decision_plain_language(
    entity: dict,
    risk_summary: dict,
    key_findings: list,
    reference_id: str = "",
) -> dict:
    """
    Generate a plain-language explanation for the person being screened —
    not for the compliance analyst. Uses Flesch-Kincaid grade ≤ 8 language.

    Returns a dict with keys: what_happened, what_we_found, what_happens_next,
    contact_info. Each is a human-readable paragraph.
    """
    tier = risk_summary.get("overall_risk_tier", "UNKNOWN")
    ref = reference_id or "your application"

    tier_framing = {
        "LOW": "completed successfully and did not raise any concerns",
        "MEDIUM": "raised some items that need a closer look before we can proceed",
        "HIGH": "flagged several concerns that require a detailed review before we can make a decision",
        "CRITICAL": "flagged serious concerns that require immediate review by our compliance team",
        "UNKNOWN": "has been received and is under review",
    }
    framing = tier_framing.get(tier, tier_framing["UNKNOWN"])

    findings_summary = ". ".join(key_findings[:2]) if key_findings else ""

    prompt = f"""You are writing a customer-facing letter explaining a KYC review outcome.
The tone must be calm, professional, and empathetic. The reader may be anxious.

Entity name: {entity.get("name")}
Review outcome: {framing}
Internal findings (do NOT quote these directly — reframe in plain English): {findings_summary}
Reference number: {ref}

Write four short paragraphs labeled exactly:
WHAT_HAPPENED: (one sentence — what the review process was)
WHAT_WE_FOUND: (one or two sentences — what was flagged, in general terms, no jargon, no regulatory citations)
WHAT_HAPPENS_NEXT: (one or two sentences — what the person should expect next, including any documents they might need to provide)
CONTACT_INFO: (one sentence — how to reach the compliance team with the reference number)

Rules:
- No acronyms. No regulatory codes (FATF, AMLD, BSA). No risk tier labels (HIGH/MEDIUM).
- Grade 8 reading level or below.
- Active voice. First person plural (we/our).
- Never say the word "suspicious" or "flagged".
- Do not apologize excessively."""

    try:
        chat = get_chat_model()
        response = await chat.client.chat.completions.create(
            model=chat.model,
            messages=[{"role": "user", "content": prompt}],
            **chat.limits(max_tokens=400, temperature=0.3),
        )
        raw = (response.choices[0].message.content or "").strip()
        return _parse_plain_language_response(raw, tier, ref)
    except Exception:  # noqa: BLE001 - any model failure falls back to the fixed letter
        return _fallback_plain_language(tier, ref)


def _parse_plain_language_response(raw: str, tier: str, ref: str) -> dict:
    sections = {
        "what_happened": "",
        "what_we_found": "",
        "what_happens_next": "",
        "contact_info": "",
    }
    key_map = {
        "WHAT_HAPPENED:": "what_happened",
        "WHAT_WE_FOUND:": "what_we_found",
        "WHAT_HAPPENS_NEXT:": "what_happens_next",
        "CONTACT_INFO:": "contact_info",
    }
    current_key = None
    for line in raw.splitlines():
        matched = False
        for prefix, section in key_map.items():
            if line.strip().startswith(prefix):
                current_key = section
                sections[current_key] = line.strip()[len(prefix) :].strip()
                matched = True
                break
        if not matched and current_key:
            sections[current_key] = (sections[current_key] + " " + line.strip()).strip()

    if not any(sections.values()):
        return _fallback_plain_language(tier, ref)
    return sections


def _fallback_plain_language(tier: str, ref: str) -> dict:
    return {
        "what_happened": (
            "We completed an account review as part of our standard onboarding process."
        ),
        "what_we_found": (
            "Our review identified some items that require further information before "
            "we can complete your application."
        ),
        "what_happens_next": (
            "A member of our compliance team will be in touch within 5 business days. "
            "You may be asked to provide additional documents."
        ),
        "contact_info": (
            f"If you have questions, please contact our compliance team and quote "
            f"reference number: {ref}."
        ),
    }
