#!/bin/bash
# Exercise the candidate cask on an Apple silicon runner with no existing Blink.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ "$(uname -m)" == arm64 ]]
if [[ -e /Applications/Blink.app || -e "$(brew --prefix)/Caskroom/blink" ]]; then
    echo "Blink is already installed. Use a clean runner." >&2
    exit 1
fi
export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export XDG_CONFIG_HOME="$work/config"
if [[ "${1:-}" == --public ]]; then
    tap=larinam/tap
else
    tap=larinam/blink-candidate
    mkdir -p "$work/repo/Casks"
    cp Casks/blink.rb "$work/repo/Casks/"
    git init --quiet -b main "$work/repo"
    git -C "$work/repo" add Casks/blink.rb
    git -C "$work/repo" -c user.name=CI -c user.email=ci@example.invalid commit -qm "Test cask"
    brew tap "$tap" "file://$work/repo"
fi
brew install --cask "$tap/blink"
app=/Applications/Blink.app
plist="$app/Contents/Info.plist"
version="$(plutil -extract CFBundleShortVersionString raw "$plist")"
grep -Fx "  version \"$version\"" Casks/blink.rb
# Since 1.1.4 the build number is calculated from the version.
if [[ "$version" != 1.1.3 ]]; then
    IFS=. read -r major minor patch <<< "$version"
    [[ "$(plutil -extract CFBundleVersion raw "$plist")" == "$((major * 1000000 + minor * 1000 + patch))" ]]
fi
[[ "$(plutil -extract BlinkChannel raw "$plist")" == release ]]
[[ "$(plutil -extract BlinkSourceRevision raw "$plist")" == "$(gh api "repos/larinam/blink/commits/v$version" --jq .sha)" ]]
[[ "$(lipo -archs "$app/Contents/MacOS/Blink")" == arm64 ]]
requirement='anchor apple generic and identifier "com.wellkernel.blink" and certificate leaf[subject.OU] = "X6ZD3Q5WS4" and certificate leaf[field.1.2.840.113635.100.6.1.13] exists'
codesign --verify --strict -R="$requirement" "$app"
xcrun stapler validate "$app"
spctl --assess --type execute --verbose=2 "$app"
brew uninstall --cask "$tap/blink"
[[ ! -e "$app" ]]
