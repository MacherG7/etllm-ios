#!/usr/bin/env python3
"""Behebt Übersetzungsfehler in Upstream: `qwen2` fehlt in mehreren switch-Blöcken."""
import re
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    code = f.read()

code = code.replace("case .qwen3, .phi4, .smollm3:", "case .qwen2, .qwen3, .phi4, .smollm3:")
code = code.replace(
    "modelType == .llama || modelType == .qwen3 ||",
    "modelType == .llama || modelType == .qwen2 || modelType == .qwen3 ||",
)
# Nur dort ergänzen, wo nicht direkt davor schon ein qwen2-Fall steht
code = re.sub(
    r"^([ \t]*)case \.qwen3: return \.qwengenerated$",
    lambda m: m[0] if code[: m.start()].rstrip().endswith("case .qwen2: return .qwengenerated")
    else f"{m[1]}case .qwen2, .qwen3: return .qwengenerated",
    code,
    flags=re.M,
)

with open(path, "w", encoding="utf-8") as f:
    f.write(code)
