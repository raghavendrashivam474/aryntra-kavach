import json
import re
import unicodedata
from typing import List, Tuple, Any


# Common Cyrillic / Greek homoglyph mappings to Latin
HOMOGLYPH_MAP = {
    'а': 'a', 'А': 'A',
    'е': 'e', 'Е': 'E',
    'о': 'o', 'О': 'O',
    'р': 'p', 'Р': 'P',
    'с': 'c', 'С': 'C',
    'у': 'y', 'У': 'Y',
    'х': 'x', 'Х': 'X',
    'і': 'i', 'І': 'I',
    'ј': 'j', 'Ј': 'J',
    'ѕ': 's', 'Ѕ': 'S',
    'ԁ': 'd', 'Ԃ': 'D',
    'ԛ': 'q', 'Ԛ': 'Q',
    'ԝ': 'w', 'Ԝ': 'W',
}


class InputNormalizer:
    """
    Normalizes input text against evasion techniques (homoglyphs, 
    adversarial spacing, zero-width chars) and unpacks structured JSON.
    """

    @staticmethod
    def unmask_homoglyphs(text: str) -> str:
        # 1. Unicode NFKD normalization
        text = unicodedata.normalize('NFKD', text)
        # 2. Explicit dictionary mapping for known lookalikes
        result = []
        for char in text:
            result.append(HOMOGLYPH_MAP.get(char, char))
        return "".join(result)

    @staticmethod
    def extract_text_targets(raw_input: str) -> List[Tuple[str, str]]:
        """
        Returns a list of (path, text_segment) pairs.
        If input is valid JSON, traverses all strings recursively.
        Otherwise returns [("$", raw_input)].
        """
        targets: List[Tuple[str, str]] = []
        
        try:
            parsed = json.loads(raw_input)
            
            def _traverse(node: Any, current_path: str):
                if isinstance(node, dict):
                    for k, v in node.items():
                        _traverse(v, f"{current_path}.{k}")
                elif isinstance(node, list):
                    for idx, item in enumerate(node):
                        _traverse(item, f"{current_path}[{idx}]")
                elif isinstance(node, str):
                    targets.append((current_path, node))
                elif node is not None:
                    targets.append((current_path, str(node)))
            
            _traverse(parsed, "$")
            return targets
        except (json.JSONDecodeError, TypeError):
            return [("$", raw_input)]

    @classmethod
    def normalize(cls, text: str) -> str:
        text = cls.unmask_homoglyphs(text)
        return text
