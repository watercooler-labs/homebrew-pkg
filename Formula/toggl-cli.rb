class TogglCli < Formula
  desc "Command-line interface for Toggl Track"
  homepage "https://github.com/watercooler-labs/toggl-cli"
  version "0.7.0"
  license "MIT"

  head do
    url "https://github.com/watercooler-labs/toggl-cli.git", branch: "main"
    on_macos do
      depends_on "rust" => :build
    end
  end

  on_macos do
    on_arm do
      url "https://github.com/watercooler-labs/toggl-cli/releases/download/v#{version}/toggl-aarch64-apple-darwin-#{version}.zip"
      sha256 "6312fa964dbfe7ec9e2c758b9d743b5b362dd2025cb66a50b6c90f2dd7dcf7da"
    end
    on_intel do
      url "https://github.com/watercooler-labs/toggl-cli/releases/download/v#{version}/toggl-x86_64-apple-darwin-#{version}.zip"
      sha256 "0656e0253440c49e885c0561dc80412ea0f4be560b15fa2f93ef37375f322d06"
    end
  end

  on_linux do
    url "https://github.com/watercooler-labs/toggl-cli/archive/refs/tags/v#{version}.tar.gz"
    sha256 "3ba77bff1c5b3abfb378a5dea283368845b51296a3035619a3e19aa33bd99f21"

    depends_on "pkgconf" => :build
    depends_on "rust" => :build
    depends_on "openssl@3"
  end

  def install
    if OS.mac? && !build.head?
      bin.install "toggl"
    else
      system "cargo", "install", *std_cargo_args
    end
    generate_completions_from_executable(bin/"toggl", "completions", shell_parameter_format: :arg)
  end

  test do
    output = shell_output("#{bin}/toggl --version")
    assert_equal "toggl #{version}", output.strip unless build.head?
    assert_match "Usage: toggl list", shell_output("#{bin}/toggl list --help")
    assert_path_exists bash_completion/"toggl"
    assert_path_exists zsh_completion/"_toggl"
    assert_path_exists fish_completion/"toggl.fish"
  end
end
