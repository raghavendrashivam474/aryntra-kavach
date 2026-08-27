import re
from typing import List, Optional
import spacy
from kavach.detectors.base import BaseDetector
from kavach.types import Finding, EntityType, ENTITY_TIER_MAP


class SpacyNERDetector(BaseDetector):
    def __init__(self, model_name: str = "en_core_web_sm"):
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            self.nlp = None

    @property
    def name(self) -> str:
        return "SpacyNERDetector"

    # Regex heuristic for internal project names like "Project Falcon"
    PROJECT_NAME_PATTERN = re.compile(
        r'\b(?:Project|Codename)\s+[A-Z][a-zA-Z0-9_-]+\b'
    )

    # Street address heuristic (e.g. 123 Main St, Apt 4B)
    STREET_ADDRESS_PATTERN = re.compile(
        r'\b\d{1,5}\s+[A-Za-z0-9\.\s]{2,25}\s+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Way|Court|Ct)\b',
        re.IGNORECASE
    )

    def detect(self, text: str) -> List[Finding]:
        findings: List[Finding] = []

        # 1. Project name heuristics (Tier 1)
        for match in self.PROJECT_NAME_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.PROJECT_NAME,
                tier=ENTITY_TIER_MAP[EntityType.PROJECT_NAME],
                confidence=0.90,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))

        # 2. Detailed street address heuristic (Tier 2)
        for match in self.STREET_ADDRESS_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.ADDRESS,
                tier=ENTITY_TIER_MAP[EntityType.ADDRESS],
                confidence=0.92,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))

        if not self.nlp:
            return findings

        # 3. Run NLP pipeline
        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                # Ensure it's not a common geographical or public noun
                if ent.text.lower() not in ["france", "owasp", "ai", "artificial intelligence"]:
                    findings.append(Finding(
                        text=ent.text,
                        entity_type=EntityType.PERSON_NAME,
                        tier=ENTITY_TIER_MAP[EntityType.PERSON_NAME],
                        confidence=0.88,
                        start=ent.start_char,
                        end=ent.end_char,
                        detector_name=self.name
                    ))
            elif ent.label_ == "ORG":
                # Skip if already identified as a project
                if not any(f.start <= ent.start_char and f.end >= ent.end_char for f in findings):
                    findings.append(Finding(
                        text=ent.text,
                        entity_type=EntityType.ORG_NAME,
                        tier=ENTITY_TIER_MAP[EntityType.ORG_NAME],
                        confidence=0.85,
                        start=ent.start_char,
                        end=ent.end_char,
                        detector_name=self.name
                    ))

        return findings
