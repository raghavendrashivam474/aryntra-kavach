from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class Tier(str, Enum):
    TIER_0_PUBLIC = "TIER_0_PUBLIC"
    TIER_1_INTERNAL = "TIER_1_INTERNAL"
    TIER_2_SENSITIVE = "TIER_2_SENSITIVE"
    TIER_3_CRITICAL = "TIER_3_CRITICAL"
    UNKNOWN = "UNKNOWN"


class EntityType(str, Enum):
    # Tier 3 - Critical
    SSN = "SSN"
    CREDIT_CARD = "CREDIT_CARD"
    API_KEY = "API_KEY"
    PASSWORD = "PASSWORD"
    PRIVATE_KEY = "PRIVATE_KEY"
    BANK_ACCOUNT = "BANK_ACCOUNT"
    MEDICAL_ID = "MEDICAL_ID"
    
    # Tier 2 - Sensitive
    PERSON_NAME = "PERSON_NAME"
    EMAIL = "EMAIL"
    PHONE = "PHONE"
    ADDRESS = "ADDRESS"
    DATE_OF_BIRTH = "DATE_OF_BIRTH"
    INTERNAL_ID = "INTERNAL_ID"
    
    # Tier 1 - Internal
    ORG_NAME = "ORG_NAME"
    PROJECT_NAME = "PROJECT_NAME"
    
    # Tier 0 - Public
    URL = "URL"
    PUBLIC_DOC = "PUBLIC_DOC"
    
    # Ambiguous / General
    AMBIGUOUS = "AMBIGUOUS"
    OTHER = "OTHER"


class PolicyAction(str, Enum):
    ALLOW = "ALLOW"
    TRANSFORM = "TRANSFORM"
    BLOCK = "BLOCK"


# Mapping from EntityType to default Tier
ENTITY_TIER_MAP: Dict[EntityType, Tier] = {
    EntityType.SSN: Tier.TIER_3_CRITICAL,
    EntityType.CREDIT_CARD: Tier.TIER_3_CRITICAL,
    EntityType.API_KEY: Tier.TIER_3_CRITICAL,
    EntityType.PASSWORD: Tier.TIER_3_CRITICAL,
    EntityType.PRIVATE_KEY: Tier.TIER_3_CRITICAL,
    EntityType.BANK_ACCOUNT: Tier.TIER_3_CRITICAL,
    EntityType.MEDICAL_ID: Tier.TIER_3_CRITICAL,
    
    EntityType.PERSON_NAME: Tier.TIER_2_SENSITIVE,
    EntityType.EMAIL: Tier.TIER_2_SENSITIVE,
    EntityType.PHONE: Tier.TIER_2_SENSITIVE,
    EntityType.ADDRESS: Tier.TIER_2_SENSITIVE,
    EntityType.DATE_OF_BIRTH: Tier.TIER_2_SENSITIVE,
    EntityType.INTERNAL_ID: Tier.TIER_2_SENSITIVE,
    
    EntityType.ORG_NAME: Tier.TIER_1_INTERNAL,
    EntityType.PROJECT_NAME: Tier.TIER_1_INTERNAL,
    
    EntityType.URL: Tier.TIER_0_PUBLIC,
    EntityType.PUBLIC_DOC: Tier.TIER_0_PUBLIC,
    
    EntityType.AMBIGUOUS: Tier.UNKNOWN,
    EntityType.OTHER: Tier.TIER_0_PUBLIC,
}


class Finding(BaseModel):
    text: str
    entity_type: EntityType
    tier: Tier
    confidence: float = Field(ge=0.0, le=1.0)
    start: int
    end: int
    detector_name: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ClassificationResult(BaseModel):
    raw_input: str
    normalized_input: str
    findings: List[Finding] = Field(default_factory=list)
    recommended_action: PolicyAction
    highest_tier: Tier
    contains_tier_3: bool = False
    contains_tier_2: bool = False
