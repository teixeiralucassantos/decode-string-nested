import random
import re

import pytest

from decode_string_nested import DecodeStringError, decode_string


def _brute_force(encoded):
    s = encoded
    while True:
        match = re.search(r"(\d+)\[([a-z]*)\]", s)
        if not match:
            return s
        s = s[: match.start()] + match.group(2) * int(match.group(1)) + s[match.end() :]


def _generate_random_encoded(rng, depth):
    parts = []
    for _ in range(rng.randint(1, 3)):
        if depth > 0 and rng.random() < 0.5:
            k = rng.randint(1, 4)
            parts.append(f"{k}[{_generate_random_encoded(rng, depth - 1)}]")
        else:
            parts.append(rng.choice("abc"))
    return "".join(parts)


class TestDecodeString:
    def test_simple_adjacent_patterns(self):
        assert decode_string("3[a]2[bc]") == "aaabcbc"

    def test_nested_patterns(self):
        assert decode_string("3[a2[c]]") == "accaccacc"

    def test_mixed_plain_text_and_patterns(self):
        assert decode_string("2[abc]3[cd]ef") == "abcabccdcdcdef"

    def test_no_patterns_at_all(self):
        assert decode_string("abc") == "abc"

    def test_an_empty_string(self):
        assert decode_string("") == ""

    def test_a_multi_digit_count(self):
        assert decode_string("10[a]") == "a" * 10

    def test_an_unmatched_opening_bracket_raises(self):
        with pytest.raises(DecodeStringError):
            decode_string("3[a")

    def test_an_unmatched_closing_bracket_raises(self):
        with pytest.raises(DecodeStringError):
            decode_string("a]")


class TestRandomStressAgainstRegexBasedExpansion:
    def test_many_random_nested_encodings_match_an_independent_reference(self):
        """The core correctness property: the single-pass two-
        stack approach must match an entirely different technique
        - repeatedly finding and expanding the innermost
        `k[s]` pattern with a regex substitution until none remain
        - across many randomly generated encodings with varying
        nesting depth."""
        rng = random.Random(1)
        for _ in range(150):
            encoded = _generate_random_encoded(rng, depth=3)
            assert decode_string(encoded) == _brute_force(encoded)
