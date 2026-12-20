cask "blink" do
  version "1.1.2,4"
  sha256 "8472b4c93a9b3e5f0e69be3f7135a9c7997f632267a43a1961596c5a4418f38a"

  url "https://github.com/larinam/blink/releases/download/v#{version.csv.first}/Blink-#{version.csv.first}-build.#{version.csv.second}-macos-arm64.zip"
  name "Blink"
  desc "Menu bar reminders for eye and movement breaks"
  homepage "https://github.com/larinam/blink"

  depends_on arch: :arm64
  depends_on macos: :tahoe

  app "Blink.app"
end
