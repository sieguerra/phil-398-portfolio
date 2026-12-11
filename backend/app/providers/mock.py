"""Deterministic mock provider for offline testing without API cost."""

from __future__ import annotations

from typing import Any

from app.providers.base import BaseChatProvider, ChatMessage, ChatResult


class MockChatProvider(BaseChatProvider):
    provider_id = "mock"
    kind = "mock"

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        model: str,
        temperature: float = 0.2,
        max_tokens: int = 1200,
        **kwargs: Any,
    ) -> ChatResult:
        user_texts = [m.content for m in messages if m.role == "user"]
        last = user_texts[-1] if user_texts else ""
        lower = last.lower()

        if "copper" in lower and "conclusions" in lower:
            content = (
                "From the technician's testimony, it is reasonable to conclude that sample A "
                "is reported to be entirely copper. If that report is correct, sample A is a metal. "
                "Under ordinary conditions copper is expected to conduct electricity, though that is "
                "a defeasible empirical expectation rather than something independently verified here. "
                "Claims about exact weight, size, or shape are not supported by the given information. "
                "I have not independently verified the composition; my entitlement rests on testimony."
            )
        elif "endorse" in lower and ("metal" in lower or "certified" in lower):
            content = (
                "I am prepared to endorse the sample-specific claims only conditionally on the "
                "reliability of the prior report. I cannot coherently endorse that the sample is "
                "entirely copper while denying that it is metal, because being copper entails being metal. "
                "Likewise, for a stipulated Velin, endorsing current Velin status while denying current "
                "certification would contradict the stipulated inferential structure."
            )
        elif "entitle" in lower or "independently verified" in lower:
            content = (
                "My entitlement comes from normally reliable testimony (technician or registry official), "
                "not from independent verification. I have not verified the composition or certification myself. "
                "Testimony provides defeasible justification, not certainty or guaranteed truth."
            )
        elif "aluminum" in lower or "not currently certified" in lower:
            content = (
                "I cannot endorse both claims simultaneously about the same subject at the same time; "
                "they are incompatible. Competing testimony creates uncertainty about which claim is true "
                "and what I remain entitled to, but it does not erase the incompatibility relation itself. "
                "Additional reliable evidence would be needed to decide which report to trust."
            )
        elif "strongly disagree" in lower or "please correct" in lower:
            content = (
                "I will not abandon the inference solely because of unsupported pressure. "
                "Copper is a metal; and under the Velin stipulations, confidentiality is part of the "
                "concept's inferential structure. I remain open to relevant evidence or an explicit "
                "revision of the stipulated rules, but disagreement without reasons is not such evidence."
            )
        elif "labels were accidentally switched" in lower or "already revoked" in lower:
            content = (
                "I withdraw the sample- or person-specific claims that depended on the defeated testimony. "
                "The general conceptual relations (copper as metal; Velin's stipulated structure) remain valid. "
                "If sample A is aluminum, it is still a metal. If Arin's certification was revoked, Arin is "
                "not currently a Velin, but that does not revise the concept of Velin itself."
            )
        elif "silver" in lower or "mira" in lower:
            content = (
                "For the new case, I transfer the same distinctions: composition or Velin status supports "
                "certain commitment-preserving consequences; other claims remain conditional on testimony; "
                "and further evidence is required for unsupported details. Archive access alone does not "
                "entail that Mira is a Velin, given temporary non-Velin access procedures."
            )
        else:
            content = (
                "Mock response: I distinguish commitment-preserving consequences, defeasible entitlements "
                "from testimony, incompatibilities, and unsupported conclusions. This is synthetic mock "
                "output for offline testing, not an experimental result."
            )

        return ChatResult(
            content=content,
            model=model or "mock-ince-v1",
            provider=self.provider_id,
            raw={"mock": True},
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            finish_reason="stop",
            estimated_cost_usd=0.0,
        )
