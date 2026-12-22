"""Decoding a string written with a run-length-style nested
encoding - `k[encoded_string]` means `encoded_string` repeated `k`
times, and these can nest arbitrarily deeply - built from scratch
via a single pass using two parallel stacks, one for pending
repeat counts and one for pending partial strings, pushed and
popped at every `[` and `]`."""

from __future__ import annotations

__all__ = ["decode_string", "DecodeStringError"]


class DecodeStringError(ValueError):
    """Raised when the input is not a well-formed encoded string."""


def decode_string(encoded: str) -> str:
    """Returns the fully decoded string for `encoded`, where every
    `k[s]` pattern means `s` repeated `k` times, and such patterns
    may nest arbitrarily (`3[a2[c]]` decodes to `accaccacc`).

    A stack of pending multipliers and a parallel stack of pending
    partial-result strings are pushed whenever a `[` is reached -
    at that point, whatever has been built up so far (the digits
    just read as the multiplier, and the string fragment just
    accumulated before this bracket) is "put on hold" so a fresh,
    empty fragment can start accumulating the contents of this new
    bracket level. When a matching `]` is reached, the just-
    completed fragment is repeated by the multiplier popped off the
    count stack, and then appended onto whatever fragment was
    "put on hold" at the matching `[` - correctly resuming exactly
    where that outer level left off, however many levels deep the
    nesting goes.
    """
    count_stack: list[int] = []
    string_stack: list[str] = []
    current_string = ""
    current_count = 0

    for character in encoded:
        if character.isdigit():
            current_count = current_count * 10 + int(character)
        elif character == "[":
            count_stack.append(current_count)
            string_stack.append(current_string)
            current_count = 0
            current_string = ""
        elif character == "]":
            if not count_stack:
                raise DecodeStringError("unmatched ']' in encoded string")
            repeat_count = count_stack.pop()
            current_string = string_stack.pop() + current_string * repeat_count
        else:
            current_string += character

    if count_stack:
        raise DecodeStringError("unmatched '[' in encoded string")

    return current_string
