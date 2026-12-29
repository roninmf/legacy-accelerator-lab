# Legacy Accelerator Lab

Older accelerators can still do useful work when software accounts for their architecture. RoninMF keeps the build notes, measurements and failed attempts here so other people with a P100 can check the work. My proprietary software benefited from the first experiment, but this repository needs none of its infrastructure.

The first case is Tesla P100 (sm_60) on a pinned llama.cpp commit. A fused RMS normalization kernel asked for 73,728 registers in a block that could use 65,536. We independently tested a one-line launch-bounds correction on two P100s. [PR #34667](https://github.com/ggml-org/llama.cpp/pull/34667) merged the same kind of fix upstream first, so use upstream on current source. Our patch is here for reproducing the older build, alongside [credit and license details](docs/attribution.md).

[Window 6](docs/window-6.md) passed numerical and sanitizer checks and ran bounded inference on both cards. The earlier Window 5 stopped on a receipt comparison bug before those checks. Window 6 did not save the response text, so it cannot establish answer quality; it also cannot give an unpatched end-to-end speed comparison because the unpatched path crashed.

The [reproduction guide](docs/reproduce.md) has the pinned build and a smaller public smoke test. The full Window 6 oracle and model are not distributed. [Research notes](docs/research.md) cover native FP16 and expert matvec ideas that still need tests. Development and maintenance are AI-assisted, and release decisions follow the [publication policy](docs/publication-policy.md).

For workstation setup, the [Precision 7820 P100 BAR guide](hardware/dell-precision-7820/README.md) documents the firmware-variable experiment, its recovery path and evidence limits.
