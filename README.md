# encdec

Encoding/decoding Swiss army knife. Zero dependencies.

## Usage

```bash
encdec.py b64e "hello world"          # Base64 encode
encdec.py b64d "aGVsbG8="            # Base64 decode
encdec.py hexe "hello"               # Hex encode
encdec.py hexd "68656c6c6f"          # Hex decode
encdec.py urle "hello world"         # URL encode
encdec.py urld "hello%20world"       # URL decode
encdec.py htmle "<b>hi</b>"          # HTML entity encode
encdec.py htmld "&lt;b&gt;"          # HTML entity decode
encdec.py rot13 "hello"              # ROT13
encdec.py jwt "eyJ..."               # Decode JWT (no verification)
encdec.py hash "text" --algo all     # Hash (md5/sha1/sha256/sha512)
encdec.py binary "hi"                # Text to binary
encdec.py binary "01101000" -d       # Binary to text
echo "data" | encdec.py b64e -       # Stdin support
```

## Philosophy

One file. Zero deps. Does one thing well.
