# Progress

## Phase 1 — Initial setup

Created the project directories, repository metadata, README, and permanent contributor instructions. Empty directories contain `.gitkeep` files so Git can track them. No business logic or dependencies were added, and nothing was pushed to GitHub.

The first environment check found incompatible Intel binaries and a missing command line tools installation. Git repository metadata was created locally on `main`. No remote was configured.

### Concepts for revision

- **Monorepo:** One repository can hold the simulator, backend, AI runtime, and shared documentation.
- **Runtime compatibility:** An installed binary may still fail if it cannot execute on the host architecture.
- **Synthetic data:** Generated payment records let us practice reconciliation without using real customer data.

## Apple Silicon environment audit

The host and a fresh interactive login shell report `arm64`. The audit found an Intel Homebrew prefix under `/usr/local`, an old Python path, an incompatible JDK 17, and an Intel Docker CLI. Xcode Command Line Tools and Apple Git now execute successfully.

| Tool | Verified result |
| --- | --- |
| Xcode Command Line Tools | `xcrun` finds the SDK and Clang runs as `arm64` (Apple Clang 21.0.0). |
| Homebrew | 7.0.24 at `/opt/homebrew`; its Ruby executable is `arm64`. |
| Python | 3.13.18 from Homebrew; `platform.machine()` reports `arm64`. |
| JDK | OpenJDK 21.0.13.1; `java` and `javac` run, and Java reports `aarch64`. Registered in the user Java Virtual Machines folder. |
| Maven | Existing Maven 3.9.12 at `/opt/maven` runs on JDK 21 and reports `aarch64`. |
| Git | Apple Git 2.54.0 runs successfully; `git status` confirms the local `main` branch. |
| Docker Desktop | Apple Silicon Desktop 4.103.0 is installed in `~/Applications/Docker.app`. The CLI reports 29.10.2 on `darwin/arm64`, and the running engine reports 29.10.2 on `linux/arm64`. |

### Configuration and preservation

- Appended native tool paths to `~/.zprofile` and `~/.zshrc`. The originals are backed up with the suffix `.ledgerpilot-before-arm64`.
- Kept the Intel Homebrew, Python, JDK, and Docker installations in place. The new JDK is selected through `JAVA_HOME` and `PATH`.
- Backed up `~/.docker/config.json` with the same suffix before launching Docker. macOS denied access to back up Docker's protected `settings-store.json`; it was not edited manually.
- Existing applications may retain their inherited environment. Open a new terminal or restart an IDE to pick up the new paths.
- Ollama and models were not installed or downloaded. No paid services or cloud resources were used.

### Concepts for revision

- **Architecture and prefixes:** Native Homebrew uses `/opt/homebrew` on Apple Silicon. The Intel installation can coexist under `/usr/local`.
- **Shell startup:** `.zprofile` runs for login shells and `.zshrc` runs for interactive shells. The previous `.zshrc` reset `PATH`, so the native paths are appended after that setup.
- **Java selection:** Maven uses `JAVA_HOME` to select its runtime. The user JDK symlink also makes JDK 21 discoverable by `java_home`.
- **Docker client and engine:** A working CLI can exist without a running engine. The audit queried both versions through the local socket.

## Phase 1 — Synthetic payment simulator

Added a seeded generator and four standard-library tests. Tested in a Linux workspace with Python 3.12. Seed 42 with 100,000 attempts produced 95,014 matched, 2,571 status mismatches, 1,240 missing settlements and 1,175 amount mismatches. These are generated labels, not model predictions or production metrics.

Next, implement reconciliation using evidence alone. Compare the output with evaluation labels in tests. Use TXN101 and TXN102 to teach evidence-based abstention. The Java service and LLM are still pending.
