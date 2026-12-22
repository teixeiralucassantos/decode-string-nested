"""Decoding nested k[encoded] strings via a stack, built from scratch."""

from .decode import DecodeStringError, decode_string

__version__ = "0.1.0"

__all__ = ["DecodeStringError", "decode_string"]
