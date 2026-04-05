#!/usr/bin/env python3
"""Sanitize Python code files to remove forbidden Unicode characters for ReportLab PDF generation."""

import re
import sys

# Patterns of forbidden characters and their safe replacements
FORBIDDEN_PATTERNS = [
    # Superscript digits
    (r'\u2070', '0'),  # ⁰
    (r'\u00b9', '1'),  # ¹
    (r'\u00b2', '<super>2</super>'),  # ²
    (r'\u00b3', '<super>3</super>'),  # ³
    (r'\u2074', '<super>4</super>'),  # ⁴
    (r'\u2075', '<super>5</super>'),  # ⁵
    (r'\u2076', '<super>6</super>'),  # ⁶
    (r'\u2077', '<super>7</super>'),  # ⁷
    (r'\u2078', '<super>8</super>'),  # ⁸
    (r'\u2079', '<super>9</super>'),  # ⁹
    # Subscript digits
    (r'\u2080', '0'),  # ₀
    (r'\u2081', '1'),  # ₁
    (r'\u2082', '<sub>2</sub>'),  # ₂
    (r'\u2083', '<sub>3</sub>'),  # ₃
    (r'\u2084', '<sub>4</sub>'),  # ₄
    (r'\u2085', '<sub>5</sub>'),  # ₅
    (r'\u2086', '<sub>6</sub>'),  # ₆
    (r'\u2087', '<sub>7</sub>'),  # ₇
    (r'\u2088', '<sub>8</sub>'),  # ₈
    (r'\u2089', '<sub>9</sub>'),  # ₉
    # Math operators
    (r'\u2212', '-'),  # −
    (r'\u00d7', 'x'),  # ×
    (r'\u221e', 'inf'),  # ∞
    (r'\u2264', '<='),  # ≤
    (r'\u2265', '>='),  # ≥
    (r'\u2260', '!='),  # ≠
    (r'\u2248', '~='),  # ≈
    (r'\u00b1', '+/-'),  # ±
    (r'\u221a', 'sqrt'),  # √
    (r'\u03c0', 'pi'),  # π
    (r'\u0394', 'Delta'),  # Δ
    (r'\u222b', 'integral'),  # ∫
    (r'\u2211', 'sum'),  # ∑
    (r'\u2220', 'angle'),  # ∠
    (r'\u22a5', 'perp'),  # ⊥
    (r'\u2245', '~='),  # ≅
    # Literal \uXXXX escapes (non-regex form)
    (r'\\u00b2', '<super>2</super>'),
    (r'\\u00b3', '<super>3</super>'),
    (r'\\u00b9', '1'),
    (r'\\u00d7', 'x'),
    (r'\\u2212', '-'),
    (r'\\u00b1', '+/-'),
    (r'\\u2248', '~='),
    (r'\\u2264', '<='),
    (r'\\u2265', '>='),
    (r'\\u221a', 'sqrt'),
    (r'\\u03c0', 'pi'),
    (r'\\u0394', 'Delta'),
    (r'\\u222b', 'integral'),
    (r'\\u2211', 'sum'),
    (r'\\u2220', 'angle'),
    (r'\\u2245', '~='),
    (r'\\u2082', '<sub>2</sub>'),
    (r'\\u2083', '<sub>3</sub>'),
    # Emoji ranges (common ones)
    (r'[\U0001F600-\U0001F64F]', '[emoji]'),
    (r'[\U0001F300-\U0001F5FF]', '[emoji]'),
    (r'[\U0001F680-\U0001F6FF]', '[emoji]'),
    (r'[\U0001F1E0-\U0001F1FF]', '[emoji]'),
    (r'[\U00002702-\U000027B0]', '[symbol]'),
    (r'[\U000024C2-\U0001F251]', '[symbol]'),
    # HTML entities
    (r'&amp;', '&'),
    (r'&lt;', '<'),
    (r'&gt;', '>'),
    (r'&quot;', '"'),
    (r'&#39;', "'"),
    (r'&apos;', "'"),
]

def sanitize_code(filepath):
    """Read a Python file, sanitize forbidden characters, and write back."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    changes = 0
    
    for pattern, replacement in FORBIDDEN_PATTERNS:
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            count = len(re.findall(pattern, content))
            changes += count
            content = new_content
    
    if changes > 0:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Sanitized {filepath}: {changes} replacement(s) made")
    else:
        print(f"Sanitized {filepath}: no changes needed")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python sanitize_code.py <file.py> [file2.py ...]")
        sys.exit(1)
    
    for filepath in sys.argv[1:]:
        sanitize_code(filepath)
