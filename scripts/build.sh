#!/bin/bash
# Aufruf: build.sh <llm/apple-Verzeichnis> <swiftpm-Branch> <Version> <Build-Nummer>
set -euo pipefail
src=$(cd "$1" && pwd)
newest=$2
version=$3
number=$4
out="$PWD/dist"
mkdir -p "$out"
project="$src/etLLM.xcodeproj/project.pbxproj"
cp "$project" "$out/project.pbxproj.orig"
python3 "$(dirname "$0")/patch.py" "$src/Application/ContentView.swift"
pinned=$(sed -nE 's/.*branch = "(swiftpm-[^"]+)";.*/\1/p' "$project" | head -1)

compile() {
  local branch=$1
  cp "$out/project.pbxproj.orig" "$project"
  sed -i '' -E "s/branch = \"swiftpm-[^\"]+\";/branch = \"$branch\";/" "$project"
  rm -rf "$out/dd" "$src/etLLM.xcodeproj/project.xcworkspace/xcshareddata/swiftpm"
  xcodebuild -project "$src/etLLM.xcodeproj" -scheme etLLM -configuration Release \
    -destination 'generic/platform=iOS' -derivedDataPath "$out/dd" \
    CODE_SIGNING_ALLOWED=NO \
    MARKETING_VERSION="$version" CURRENT_PROJECT_VERSION="$number" \
    INFOPLIST_KEY_NSCameraUsageDescription="Fotos aufnehmen, um sie dem lokalen Modell zu zeigen." \
    build
}

used=$newest
if ! compile "$newest"; then
  echo "::warning::Build mit $newest fehlgeschlagen, nutze den Upstream-Stand $pinned."
  used=$pinned
  compile "$pinned"
fi

app="$out/dd/Build/Products/Release-iphoneos/etLLM.app"
# Ad-hoc signieren, damit die Entitlements beim Neu-Signieren auf dem iPhone erhalten bleiben
if [ -d "$app/Frameworks" ]; then
  find "$app/Frameworks" -maxdepth 1 -mindepth 1 -exec codesign --force --sign - {} \;
fi
codesign --force --sign - --generate-entitlement-der \
  --entitlements "$src/Entitlements/App.entitlements" "$app"

rm -rf "$out/Payload"
mkdir "$out/Payload"
cp -R "$app" "$out/Payload/"
(cd "$out" && zip -qry etLLM.ipa Payload)

cp "$app/Info.plist" "$out/Info.plist"
cp "$src/Entitlements/App.entitlements" "$out/App.entitlements"
cp "$src/Assets/Assets.xcassets/AppIcon.appiconset/logo.png" "$out/icon.png"
printf 'VERSION=%s\nUSED_BRANCH=%s\n' "$version" "$used" > "$out/build.env"
rm -rf "$out/dd" "$out/Payload" "$out/project.pbxproj.orig"
ls -lh "$out"
