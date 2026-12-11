#!/usr/bin/env python3
"""Lädt IPA, Icon und source.json in den privaten Download-Worker."""
import datetime
import json
import os
import plistlib
import sys
import time
import urllib.request

CHUNK = 20 * 1024 * 1024  # KV-Limit sind 25 MiB pro Wert

dist = sys.argv[1]
base = os.environ["PUBLISH_URL"].rstrip("/")
public = f"{base}/{os.environ['PUBLISH_PATH']}"
key = os.environ["PUBLISH_KEY"]


def call(method, path, data=None):
    req = urllib.request.Request(
        f"{base}{path}",
        data=data,
        method=method,
        headers={"Authorization": f"Bearer {key}", "User-Agent": "ipa-publisher"},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=300) as res:
                return res.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def read(name):
    with open(os.path.join(dist, name), "rb") as f:
        return f.read()


info = plistlib.loads(read("Info.plist"))
entitlements = plistlib.loads(read("App.entitlements"))
env = dict(line.split("=", 1) for line in read("build.env").decode().split())
version = info["CFBundleShortVersionString"]
ipa = read("etLLM.ipa")

parts = []
for i in range(0, len(ipa), CHUNK):
    name = f"ipa-{version}-{i // CHUNK}"
    call("PUT", f"/upload/{name}", ipa[i : i + CHUNK])
    parts.append(name)
call("PUT", f"/upload/ipa-{version}", json.dumps({"parts": parts, "size": len(ipa)}).encode())
call("PUT", "/upload/icon", read("icon.png"))

source = {
    "name": "Meine etLLM Source",
    "identifier": "de.macherg7.etllm.source",
    "apps": [
        {
            "name": "etLLM",
            "bundleIdentifier": info["CFBundleIdentifier"],
            "developerName": "PyTorch / ExecuTorch (eigener Build)",
            "subtitle": "LLMs lokal auf dem iPhone",
            "localizedDescription": "Demo-App von ExecuTorch. Modell (.pte) und tokenizer.json über die Dateien-App in den Ordner etLLM legen.",
            "iconURL": f"{public}/icon.png",
            "versions": [
                {
                    "version": version,
                    "buildVersion": info["CFBundleVersion"],
                    "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "localizedDescription": f"ExecuTorch {env['USED_BRANCH']}",
                    "downloadURL": f"{public}/etLLM-{version}.ipa",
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
call("PUT", "/upload/source", json.dumps(source, ensure_ascii=False, indent=2).encode())
call("POST", "/prune", json.dumps({"keep": 2}).encode())
print(f"Veröffentlicht: etLLM {version}")
