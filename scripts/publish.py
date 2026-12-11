#!/usr/bin/env python3
"""Erzeugt dist/source.json; sie wird zusammen mit IPA und Icon ans Release gehängt."""
import datetime
import json
import os
import plistlib
import sys

dist = sys.argv[1]
repo = os.environ["GITHUB_REPOSITORY"]


def read(name):
    with open(os.path.join(dist, name), "rb") as f:
        return f.read()


info = plistlib.loads(read("Info.plist"))
entitlements = plistlib.loads(read("App.entitlements"))
env = dict(line.split("=", 1) for line in read("build.env").decode().split())
version = info["CFBundleShortVersionString"]
ipa = read("etLLM.ipa")
public = f"https://github.com/{repo}/releases/download/v{version}"

source = {
    "name": "etLLM (inoffizieller Build)",
    "identifier": "de.macherg7.etllm.source",
    "apps": [
        {
            "name": "etLLM",
            "bundleIdentifier": info["CFBundleIdentifier"],
            "developerName": "Inoffizieller Build der ExecuTorch-Demo",
            "subtitle": "LLMs lokal auf dem iPhone",
            "localizedDescription": "Demo-App von ExecuTorch. Modell (.pte) und tokenizer.json über die Dateien-App in den Ordner etLLM legen.",
            "iconURL": f"{public}/icon.png",
            "versions": [
                {
                    "version": version,
                    "buildVersion": info["CFBundleVersion"],
                    "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "localizedDescription": f"ExecuTorch {env['USED_BRANCH']}",
                    "downloadURL": f"{public}/etLLM.ipa",
                    "size": len(ipa),
                    "minOSVersion": info.get("MinimumOSVersion", "17.0"),
                }
            ],
            "appPermissions": {
                "entitlements": sorted(entitlements),
                "privacy": {k: v for k, v in info.items() if k.endswith("UsageDescription")},
            },
        }
    ],
    "news": [],
}
with open(os.path.join(dist, "source.json"), "w", encoding="utf-8") as f:
    json.dump(source, f, ensure_ascii=False, indent=2)
print(f"Vorbereitet: etLLM {version}")
