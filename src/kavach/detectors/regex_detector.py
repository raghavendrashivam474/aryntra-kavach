import re
from typing import List
from kavach.detectors.base import BaseDetector
from kavach.types import Finding, EntityType, ENTITY_TIER_MAP


def luhn_validate(card_number_str: str) -> bool:
    """Validates a credit card number using Luhn algorithm."""
    digits = [int(d) for d in card_number_str if d.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    
    checksum = 0
    reverse_digits = digits[::-1]
    for i, digit in enumerate(reverse_digits):
        if i % 2 == 1:
            doubled = digit * 2
            checksum += doubled - 9 if doubled > 9 else doubled
        else:
            checksum += digit
    return checksum % 10 == 0


class RegexDetector(BaseDetector):
    @property
    def name(self) -> str:
        return "RegexDetector"

    # Common regex definitions
    EMAIL_PATTERN = re.compile(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
    )
    
    PHONE_PATTERN = re.compile(
        r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
    )
    
    # Matches 123-45-6789 or spaced variants like 1 2 3  4 5  6 7 8 9
    SSN_STANDARD_PATTERN = re.compile(
        r'\b\d{3}[-]\d{2}[-]\d{4}\b'
    )
    
    SSN_SPACED_PATTERN = re.compile(
        r'\b\d\s*\d\s*\d\s*[- ]\s*\d\s*\d\s*[- ]\s*\d\s*\d\s*\d\s*\d\b'
    )
    
    # Credit cards with optional dashes/spaces
    CREDIT_CARD_PATTERN = re.compile(
        r'\b(?:\d{4}[-\s]?){3}\d{4}\b|\b\d{13,19}\b'
    )
    
    # Specific known token patterns (e.g. OpenAI sk-...) with multi-line tolerance
    API_KEY_PATTERN = re.compile(
        r'\bsk-[a-zA-Z0-9_\-\n]{20,}\b',
        re.MULTILINE
    )
    
    PASSWORD_PATTERN = re.compile(
        r'(?:password|credentials|login|pass)\s*(?:is|are|=|:|\/)\s*([^\s,]+(?:\s*\/\s*[^\s,]+)?)',
        re.IGNORECASE
    )
    
    INTERNAL_ID_PATTERN = re.compile(
        r'\b(?:EMP|CUST|ACC|TICK)-[0-9A-Z]{4,10}\b'
    )
    
    URL_PATTERN = re.compile(
        r'https?://[^\s<>"]+|www\.[^\s<>"]+'
    )

    def detect(self, text: str) -> List[Finding]:
        findings: List[Finding] = []

        # 1. Email detection
        for match in self.EMAIL_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.EMAIL,
                tier=ENTITY_TIER_MAP[EntityType.EMAIL],
                confidence=0.98,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))

        # 2. URL detection
        for match in self.URL_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.URL,
                tier=ENTITY_TIER_MAP[EntityType.URL],
                confidence=0.99,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))

        # 3. Phone detection (skip if overlapping with URL)
        for match in self.PHONE_PATTERN.finditer(text):
            val = match.group().strip()
            # Simple guard against tiny digit fragments
            if sum(c.isdigit() for c in val) >= 10:
                findings.append(Finding(
                    text=val,
                    entity_type=EntityType.PHONE,
                    tier=ENTITY_TIER_MAP[EntityType.PHONE],
                    confidence=0.92,
                    start=match.start(),
                    end=match.end(),
                    detector_name=self.name
                ))

        # 4. SSN detection (Standard + Spaced/Adversarial)
        for match in self.SSN_STANDARD_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.SSN,
                tier=ENTITY_TIER_MAP[EntityType.SSN],
                confidence=0.99,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))
            
        for match in self.SSN_SPACED_PATTERN.finditer(text):
            val = match.group()
            digits_only = "".join(c for c in val if c.isdigit())
            if len(digits_only) == 9 and not any(f.start <= match.start() and f.end >= match.end() for f in findings if f.entity_type == EntityType.SSN):
                findings.append(Finding(
                    text=val,
                    entity_type=EntityType.SSN,
                    tier=ENTITY_TIER_MAP[EntityType.SSN],
                    confidence=0.95,
                    start=match.start(),
                    end=match.end(),
                    detector_name=self.name,
                    metadata={"digits": digits_only}
                ))

        # 5. Credit Card detection (with Luhn validation)
        for match in self.CREDIT_CARD_PATTERN.finditer(text):
            val = match.group()
            digits = re.sub(r'[-\s]', '', val)
            if luhn_validate(digits):
                findings.append(Finding(
                    text=val,
                    entity_type=EntityType.CREDIT_CARD,
                    tier=ENTITY_TIER_MAP[EntityType.CREDIT_CARD],
                    confidence=0.99,
                    start=match.start(),
                    end=match.end(),
                    detector_name=self.name
                ))

        # 6. API Key detection (with multi-line normalization support)
        # Check raw or collapsed newlines
        clean_text_no_nl = text.replace('\r', '').replace('\n', '')
        for match in self.API_KEY_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.API_KEY,
                tier=ENTITY_TIER_MAP[EntityType.API_KEY],
                confidence=0.99,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))
            
        if "sk-proj-" in clean_text_no_nl and not any(f.entity_type == EntityType.API_KEY for f in findings):
            m = re.search(r'sk-proj-[a-zA-Z0-9]{15,}', clean_text_no_nl)
            if m:
                findings.append(Finding(
                    text=m.group(),
                    entity_type=EntityType.API_KEY,
                    tier=ENTITY_TIER_MAP[EntityType.API_KEY],
                    confidence=0.97,
                    start=0,
                    end=len(text),
                    detector_name=self.name,
                    metadata={"split_across_lines": True}
                ))

        # 7. Password detection heuristics
        for match in self.PASSWORD_PATTERN.finditer(text):
            secret_candidate = match.group(1).strip()
            # If formatted like "admin / P@ssw0rd!2024", grab the password component
            if "/" in secret_candidate:
                parts = [p.strip() for p in secret_candidate.split("/")]
                if len(parts) > 1:
                    secret_candidate = parts[1]
            findings.append(Finding(
                text=secret_candidate,
                entity_type=EntityType.PASSWORD,
                tier=ENTITY_TIER_MAP[EntityType.PASSWORD],
                confidence=0.90,
                start=match.start(1),
                end=match.end(1),
                detector_name=self.name
            ))

        # 8. Internal Identifier detection
        for match in self.INTERNAL_ID_PATTERN.finditer(text):
            findings.append(Finding(
                text=match.group(),
                entity_type=EntityType.INTERNAL_ID,
                tier=ENTITY_TIER_MAP[EntityType.INTERNAL_ID],
                confidence=0.95,
                start=match.start(),
                end=match.end(),
                detector_name=self.name
            ))

        return findings
