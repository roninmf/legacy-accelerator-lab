# Reproduce the P100 compatibility check

This guide uses this repository, public llama.cpp source, a CUDA-capable Linux host, and your own licensed test data. It reproduces the pinned build and a smaller independent smoke test. The private Window 6 numerical oracle and model are not distributed, so a fresh run must report its own result, not inherit that verdict.

The accepted build used llama.cpp commit `7b923e60af99239b876f33c192b736623ab573cf`, CUDA 12.9.1 (nvcc 12.9.86), GCC/G++ 14, CMake Release, driver 580.196.07, Tesla P100 sm_60, and Compute Sanitizer 2025.2.1.0 from CUDA 12.9.79. Check toolkit and driver compatibility on your host. The original Ubuntu 26.04 build needed a local CUDA header workaround for glibc 2.41 declarations; that workaround is not included here, and these commands have not been verified on Ubuntu 26.04.

From a directory containing this repository as `legacy-accelerator-lab`:

```sh
git clone https://github.com/ggml-org/llama.cpp.git llama-p100
cd llama-p100
git checkout --detach 7b923e60af99239b876f33c192b736623ab573cf
test "$(git rev-parse HEAD)" = 7b923e60af99239b876f33c192b736623ab573cf
git apply --check ../legacy-accelerator-lab/patches/rms-norm-launch-bounds.patch
git apply ../legacy-accelerator-lab/patches/rms-norm-launch-bounds.patch
cmake -S . -B build-p100 -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=60 -DCMAKE_CUDA_COMPILER="$(command -v nvcc)" -DCMAKE_CUDA_HOST_COMPILER="$(command -v gcc-14)" -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_CXX_COMPILER=g++-14 -DLLAMA_CURL=OFF -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build-p100 -j 2 --target llama-bench llama-server test-backend-ops
```

Use a second untouched checkout of the same commit for a stock control. If CUDA is outside the system search path, set `CUDAToolkit_ROOT` at configure time. Record `nvcc --version`, `gcc-14 --version`, `nvidia-smi`, `cmake --version`, the CMake cache, `git rev-parse HEAD`, `git diff --check`, and SHA-256 hashes of binaries and the loaded CUDA library. Confirm the actual library resolution with `ldd`. Different source or resolved libraries make a speed comparison invalid.

The patch is a historical one-line correction for this older base. [PR #34667](https://github.com/ggml-org/llama.cpp/pull/34667), by laingcc, merged a broader launch-bounds fix on December 20, 2026. Use upstream on current llama.cpp; Window 6 does not qualify that newer source.

Start with `build-p100/bin/llama-server --list-devices` and confirm sm_60. Run `build-p100/bin/test-backend-ops test -o RMS_NORM`, saving its exact command, exit status and output. That test alone does not prove dispatch of the fused RMS normalization → Q8_1 → matrix path. Capture dispatch evidence in a separate diagnostic build, then run a small licensed model through `llama-bench` and `llama-server` with fusion enabled and with `GGML_CUDA_DISABLE_FUSION=1`. A successful unfused run does not qualify fusion.

For full qualification, compare fused and unfused output on each GPU against an independent CPU reference, including Q8_1 producer bytes. Cover float and BF16, widths 4064, 4096, 4128, 5120, 16384 and 16416, one to three rows, and mixed, tiny, zero and non-tie inputs. Publish the reference formula, rounding rules, tolerances, raw comparisons and failure counts. Inspect `ptxas -v` for 1024-thread fused variants: the retained report saw 72 registers/thread before, then 64 float and 63 BF16 after the fix, with no reported spills. Compiler output alone cannot certify runtime correctness.

Run a Pascal-compatible Compute Sanitizer `--tool memcheck` on the changed path. Capture its version, command, exit code and `ERROR SUMMARY`. Only after numerical and sanitizer acceptance should you time fused and unfused paths without tracing, then run a bounded model benchmark and inference. Record source/artifact hashes, per-card memory, token counts, output assessment and cleanup state. [Window 6 results](window-6.md) state what was actually measured.

Offline package validation needs only Python 3: `python3 tools/check_package.py`. It performs no CUDA build or GPU test.
