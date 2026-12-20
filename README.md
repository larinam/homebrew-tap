# Blink for Homebrew

[**Blink**](https://github.com/larinam/blink) is a macOS menu bar app that reminds you to blink, rest your eyes and take movement breaks. This tap installs the latest numbered preview, signed with Developer ID and notarized by Apple.

Requires Apple silicon (M1 or later), macOS 26 or later and [Homebrew](https://brew.sh/).

## Install

```sh
brew install --cask larinam/tap/blink
```

Open **Blink** in Applications. Look for the eye icon in your menu bar after setup.

Already installed Blink from a ZIP? Quit the app and move the existing `Blink.app` out of Applications before running the install command. Your settings are stored separately. Keep the old copy until the new one opens successfully.

## Update

Quit Blink, then run

```sh
brew update
brew upgrade --cask larinam/tap/blink
```

## Uninstall

```sh
brew uninstall --cask larinam/tap/blink
```

## How this tap updates

The [Blink cask workflow](https://github.com/larinam/homebrew-tap/actions/workflows/blink.yml) checks hourly for [new numbered releases](https://github.com/larinam/blink/releases/latest). It skips the rolling Development preview. Each update checks the release manifest, GitHub asset digests and the published ZIP checksum. A clean Mac installs the candidate, verifies the app's signature, notarization ticket and source revision, then uninstalls it. Only a matching cask can be committed.

Maintainers can run **Actions → Blink cask → Run workflow** on `main` to check immediately. If GitHub disables the schedule after prolonged inactivity, re-enable the workflow there.

For installation problems, [open a tap issue](https://github.com/larinam/homebrew-tap/issues). For app feedback, use [Blink issues](https://github.com/larinam/blink/issues).
