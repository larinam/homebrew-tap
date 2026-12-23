cask "blink" do
  version "1.1.3,18"
  sha256 "f6f433ed73d12f73a229b07badbab2e8759fee6462a895778ef1cb66739edb65"

  url "https://github.com/larinam/blink/releases/download/v#{version.csv.first}/Blink-#{version.csv.first}-build.#{version.csv.second}-macos-arm64.zip"
  name "Blink"
  desc "Menu bar reminders for eye and movement breaks"
  homepage "https://github.com/larinam/blink"

  depends_on arch: :arm64
  depends_on macos: :tahoe

  app "Blink.app"
end
