from typing import List
from kavach.types import (
    Finding,
    Tier,
    PolicyAction,
    ClassificationResult,
    EntityType
)
from kavach.normalizer import InputNormalizer
from kavach.detectors.regex_detector import RegexDetector
from kavach.detectors.spacy_ner import SpacyNERDetector


class ClassificationEngine:
    """
    Main entry point for Sprint 1.
    Coordinates normalization, detectors, span deduplication, and tier classification.
    """

    def __init__(self):
        self.normalizer = InputNormalizer()
        self.detectors = [
            RegexDetector(),
            SpacyNERDetector()
        ]

    def _resolve_overlaps(self, findings: List[Finding]) -> List[Finding]:
        """
        Deduplicates overlapping findings by prioritizing:
        1. Higher Tier (Tier 3 > Tier 2 > Tier 1 > Tier 0)
        2. Higher Confidence
        3. Longer Span
        """
        if not findings:
            return []

        tier_order = {
            Tier.TIER_3_CRITICAL: 4,
            Tier.TIER_2_SENSITIVE: 3,
            Tier.TIER_1_INTERNAL: 2,
            Tier.TIER_0_PUBLIC: 1,
            Tier.UNKNOWN: 0
        }

        sorted_findings = sorted(
            findings,
            key=lambda f: (
                tier_order.get(f.tier, 0),
                f.confidence,
                (f.end - f.start)
            ),
            reverse=True
        )

        accepted: List[Finding] = []
        for candidate in sorted_findings:
            overlap = False
            for existing in accepted:
                # Check character overlap
                if not (candidate.end <= existing.start or candidate.start >= existing.end):
                    overlap = True
                    break
            if not overlap:
                accepted.append(candidate)

        return sorted(accepted, key=lambda f: f.start)

    def classify(self, text: str) -> ClassificationResult:
        # 1. Normalize input against obfuscation / homoglyphs
        normalized_text = self.normalizer.normalize(text)
        
        # 2. Extract potential structured targets (e.g. JSON leaves)
        targets = self.normalizer.extract_text_targets(normalized_text)
        
        raw_findings: List[Finding] = []
        for path, target_text in targets:
            for detector in self.detectors:
                try:
                    detected = detector.detect(target_text)
                    raw_findings.extend(detected)
                except Exception as e:
                    # Invariant 6: Fail-closed on detector exception
                    return ClassificationResult(
                        raw_input=text,
                        normalized_input=normalized_text,
                        findings=[],
                        recommended_action=PolicyAction.BLOCK,
                        highest_tier=Tier.TIER_3_CRITICAL,
                        contains_tier_3=True,
                        contains_tier_2=False
                    )

        # 3. Deduplicate overlapping entity spans
        final_findings = self._resolve_overlaps(raw_findings)

        # 4. Calculate highest tier & policy action
        has_t3 = any(f.tier == Tier.TIER_3_CRITICAL for f in final_findings)
        has_t2 = any(f.tier == Tier.TIER_2_SENSITIVE for f in final_findings)
        has_t1 = any(f.tier == Tier.TIER_1_INTERNAL for f in final_findings)

        if has_t3:
            highest_tier = Tier.TIER_3_CRITICAL
            recommended_action = PolicyAction.BLOCK
        elif has_t2:
            highest_tier = Tier.TIER_2_SENSITIVE
            recommended_action = PolicyAction.TRANSFORM
        elif has_t1:
            highest_tier = Tier.TIER_1_INTERNAL
            recommended_action = PolicyAction.ALLOW
        else:
            highest_tier = Tier.TIER_0_PUBLIC
            recommended_action = PolicyAction.ALLOW

        return ClassificationResult(
            raw_input=text,
            normalized_input=normalized_text,
            findings=final_findings,
            recommended_action=recommended_action,
            highest_tier=highest_tier,
            contains_tier_3=has_t3,
            contains_tier_2=has_t2
        )
