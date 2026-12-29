"""Check that the public, CPU-only release package is complete."""
import re
import hashlib
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
required = (
    "README.md", "LICENSE", "third_party/llama.cpp-LICENSE", "docs/attribution.md", "docs/window-6.md",
    "docs/reproduce.md", "docs/research.md", "docs/publication-policy.md",
    "patches/rms-norm-launch-bounds.patch", ".github/workflows/validate.yml",
    "hardware/dell-precision-7820/README.md", "hardware/dell-precision-7820/PROVENANCE.md",
    "hardware/dell-precision-7820/BUILD-NOTES.md", "hardware/dell-precision-7820/TROUBLESHOOTING.md",
    "hardware/dell-precision-7820/FAN-CONTROL.md",
    "hardware/dell-precision-7820/read-mmio.nsh", "hardware/dell-precision-7820/write-mmio.nsh",
    "hardware/dell-precision-7820/restore-mmio.nsh", "hardware/dell-precision-7820/inspect-efivar.py",
)
for name in required:
    path = root / name
    assert path.is_file() and path.stat().st_size > 0, name

result = (root / "docs/window-6.md").read_text()
for witness in ("40 kernel cases", "Twelve Compute Sanitizer", "Window 5", "14.58 tokens/s"):
    assert witness in result, witness

patch = (root / "patches/rms-norm-launch-bounds.patch").read_text()
assert "+static __global__ void __launch_bounds__(block_size) rms_norm_f32" in patch
assert "7b923e60af99239b876f33c192b736623ab573cf" in (root / "docs/reproduce.md").read_text()

historical_scripts = {
    "read-mmio.nsh": "8590b17ea55ac1a228e745f879de2437618bcba090595dc6e43357dbf5a9592d",
    "write-mmio.nsh": "a636857bd0d1fb44d29578413ad574492db619e48f38a1c6a56b55c6c30544ad",
    "restore-mmio.nsh": "635de2b26db8dce38942cb9c328260a9643be55f57b375f58c78e8b85b877f46",
}
for name, digest in historical_scripts.items():
    assert hashlib.sha256((root / "hardware/dell-precision-7820" / name).read_bytes()).hexdigest() == digest, name
assert not list((root / "hardware/dell-precision-7820").glob("*.efi"))

if "--scan" in sys.argv:
    names = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=root, text=True).splitlines()
    blocked_names = re.compile(r"(^|/)(\.env[^/]*|id_rsa|id_ed25519|.*\.gguf|.*\.pem|.*\.key)$", re.I)
    blocked_content = re.compile(r"/Users/|/home/|/Volumes/|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|gh[opusr]_[A-Za-z0-9]{20,}|-----BEGIN (?:OPENSSH |RSA )?PRIVATE KEY-----")
    for name in names:
        assert not blocked_names.search(name), f"private-looking file: {name}"
        if name == "tools/check_package.py":
            continue  # The scan patterns themselves would match.
        data = (root / name).read_text(errors="replace")
        assert not blocked_content.search(data), f"private-looking content: {name}"
print("Public package check passed; no CUDA run performed.")
