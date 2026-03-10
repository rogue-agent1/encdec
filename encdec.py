#!/usr/bin/env python3
"""encdec — encoding/decoding Swiss army knife.

Zero dependencies. Base64, hex, URL, HTML, ROT13, binary, JWT decode.

Usage:
    encdec.py b64e "hello world"        # base64 encode
    encdec.py b64d "aGVsbG8gd29ybGQ="   # base64 decode
    encdec.py hexe "hello"              # hex encode
    encdec.py hexd "68656c6c6f"         # hex decode
    encdec.py urle "hello world"        # URL encode
    encdec.py urld "hello%20world"      # URL decode
    encdec.py htmle "<b>hi</b>"         # HTML entity encode
    encdec.py htmld "&lt;b&gt;"         # HTML entity decode
    encdec.py rot13 "hello"             # ROT13
    encdec.py jwt "eyJ..."              # Decode JWT (no verification)
    encdec.py hash "text" [--algo sha256]
    echo "data" | encdec.py b64e -      # stdin
"""

import argparse
import base64
import hashlib
import html
import json
import sys
import urllib.parse


def read_input(text: str) -> str:
    if text == '-':
        return sys.stdin.read().rstrip('\n')
    return text


def cmd_b64e(args):
    data = read_input(args.text)
    print(base64.b64encode(data.encode()).decode())

def cmd_b64d(args):
    data = read_input(args.text)
    # Handle URL-safe base64 too
    data = data.replace('-', '+').replace('_', '/')
    # Add padding
    padding = 4 - len(data) % 4
    if padding != 4:
        data += '=' * padding
    try:
        print(base64.b64decode(data).decode('utf-8', errors='replace'))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_hexe(args):
    data = read_input(args.text)
    print(data.encode().hex())

def cmd_hexd(args):
    data = read_input(args.text).replace(' ', '').replace('0x', '').replace(':', '')
    try:
        print(bytes.fromhex(data).decode('utf-8', errors='replace'))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_urle(args):
    print(urllib.parse.quote(read_input(args.text), safe=''))

def cmd_urld(args):
    print(urllib.parse.unquote(read_input(args.text)))

def cmd_htmle(args):
    print(html.escape(read_input(args.text)))

def cmd_htmld(args):
    print(html.unescape(read_input(args.text)))

def cmd_rot13(args):
    data = read_input(args.text)
    result = []
    for c in data:
        if 'a' <= c <= 'z':
            result.append(chr((ord(c) - ord('a') + 13) % 26 + ord('a')))
        elif 'A' <= c <= 'Z':
            result.append(chr((ord(c) - ord('A') + 13) % 26 + ord('A')))
        else:
            result.append(c)
    print(''.join(result))

def cmd_jwt(args):
    token = read_input(args.text)
    parts = token.split('.')
    if len(parts) < 2:
        print("Error: not a valid JWT (need at least 2 parts)", file=sys.stderr)
        sys.exit(1)

    labels = ['Header', 'Payload', 'Signature']
    for i, part in enumerate(parts):
        label = labels[i] if i < len(labels) else f'Part {i}'
        if i == 2:
            print(f"\n{label}: {part[:20]}..." if len(part) > 20 else f"\n{label}: {part}")
            continue
        # Decode base64url
        padded = part + '=' * (4 - len(part) % 4)
        try:
            decoded = base64.urlsafe_b64decode(padded)
            data = json.loads(decoded)
            print(f"\n{label}:")
            print(json.dumps(data, indent=2))
        except Exception:
            print(f"\n{label}: (cannot decode)")

def cmd_hash(args):
    data = read_input(args.text).encode()
    algo = args.algo

    if algo == 'all':
        for name in ['md5', 'sha1', 'sha256', 'sha512']:
            h = hashlib.new(name, data).hexdigest()
            print(f"  {name:<8} {h}")
    else:
        try:
            h = hashlib.new(algo, data).hexdigest()
            print(h)
        except ValueError:
            print(f"Unknown algorithm: {algo}", file=sys.stderr)
            sys.exit(1)

def cmd_binary(args):
    data = read_input(args.text)
    if args.decode:
        # Binary string to text
        bits = data.replace(' ', '')
        chars = [chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8)]
        print(''.join(chars))
    else:
        # Text to binary
        print(' '.join(format(ord(c), '08b') for c in data))


def main():
    parser = argparse.ArgumentParser(description="encdec — encoding Swiss army knife")
    sub = parser.add_subparsers(dest="cmd")

    for name, fn in [
        ("b64e", "Base64 encode"), ("b64d", "Base64 decode"),
        ("hexe", "Hex encode"), ("hexd", "Hex decode"),
        ("urle", "URL encode"), ("urld", "URL decode"),
        ("htmle", "HTML encode"), ("htmld", "HTML decode"),
        ("rot13", "ROT13"), ("jwt", "Decode JWT"),
    ]:
        p = sub.add_parser(name, help=fn)
        p.add_argument("text", help="Text to process (or - for stdin)")

    p = sub.add_parser("hash", help="Hash text")
    p.add_argument("text", help="Text to hash")
    p.add_argument("--algo", "-a", default="sha256",
                   help="Algorithm (md5, sha1, sha256, sha512, all)")

    p = sub.add_parser("binary", help="Binary encode/decode")
    p.add_argument("text", help="Text or binary string")
    p.add_argument("--decode", "-d", action="store_true", help="Decode binary to text")

    args = parser.parse_args()
    if not args.cmd:
        parser.print_help()
        sys.exit(1)

    cmds = {
        'b64e': cmd_b64e, 'b64d': cmd_b64d, 'hexe': cmd_hexe, 'hexd': cmd_hexd,
        'urle': cmd_urle, 'urld': cmd_urld, 'htmle': cmd_htmle, 'htmld': cmd_htmld,
        'rot13': cmd_rot13, 'jwt': cmd_jwt, 'hash': cmd_hash, 'binary': cmd_binary,
    }
    cmds[args.cmd](args)


if __name__ == "__main__":
    main()
