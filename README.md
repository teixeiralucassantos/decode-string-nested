# decode-string-nested

Decoding a string written with a run-length-style nested
encoding - `k[encoded_string]` means `encoded_string` repeated `k`
times, nesting arbitrarily deeply - built entirely from scratch
via a single pass using two parallel stacks.

## Decisions worth knowing

- **Two parallel stacks - one for pending repeat counts, one for
  pending partial strings - are pushed at every `[`**, putting on
  hold whatever multiplier and string fragment had been
  accumulated so far, so a fresh, empty fragment can start
  accumulating the contents of the new bracket level.
- **At every `]`, the just-completed fragment is repeated by the
  multiplier popped off the count stack, then appended onto
  whatever fragment was put on hold at the matching `[`** - this
  correctly resumes exactly where the outer level left off,
  however many levels deep the nesting goes, since each `]`
  exactly undoes the "put on hold" that its matching `[` did.
- **Digits are accumulated into a running count** (`current_count
  = current_count * 10 + int(character)`) rather than assuming a
  single-digit repeat count, which is what makes multi-digit
  counts like `10[a]` work correctly.
- **An unmatched `[` or `]` is explicitly detected and raises
  `DecodeStringError`** - an empty count stack at a `]` means there
  was no corresponding `[`, and a non-empty count stack after the
  whole string has been processed means some `[` was never closed.

## Usage

```python
from decode_string_nested import decode_string

decode_string("3[a]2[bc]")    # 'aaabcbc'
decode_string("3[a2[c]]")     # 'accaccacc'
decode_string("2[abc]3[cd]ef")  # 'abcabccdcdcdef'
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a data-decompression
scenario, adjacent and mixed-pattern cases, a multi-digit-count
case, malformed-input error cases, and 150 randomly generated
nested encodings matched against an entirely different reference
technique (repeatedly expanding the innermost pattern via regex
substitution).

- `test_many_random_nested_encodings_match_an_independent_reference`
  is the strongest available correctness check - confirming the
  single-pass two-stack approach agrees with a completely
  different expansion technique across many randomly generated
  encodings with varying nesting depth.

## Known limitations

- Only recognizes lowercase letters as literal characters and
  digits as part of a repeat count, matching the classic problem's
  own input convention; uppercase letters, spaces, or other
  characters are not explicitly rejected but are also not part of
  the tested input space.
- Does not detect a count with no following `[` (e.g. a bare
  `"3"` with no bracket at all) as malformed; such input is
  silently absorbed into `current_count` and discarded at the end
  of the string, since there is no bracket event to ever consume
  it.
