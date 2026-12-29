class TogglCli < Formula
  desc "Command-line interface for Toggl Track"
  homepage "https://github.com/watercooler-labs/toggl-cli"
  version "0.7.1"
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
      sha256 "d7a515b74fbbb67828acbdb70bbb33efd96c2b70131bb5f80fdb1021a097742a"
    end
    on_intel do
      url "https://github.com/watercooler-labs/toggl-cli/releases/download/v#{version}/toggl-x86_64-apple-darwin-#{version}.zip"
      sha256 "d205e2c150dec22f8c05d99ef1aa804b46ae490c03468cc28f53008055853c5a"
    end
  end

  on_linux do
    url "https://github.com/watercooler-labs/toggl-cli/archive/refs/tags/v#{version}.tar.gz"
    sha256 "e45697776e8393e9e1f1658d35a8b61903b6ed67297a7ee36ce1a1408ff36b00"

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
