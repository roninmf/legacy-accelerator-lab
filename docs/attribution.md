# Licenses and credit

The original material in this repository is offered under the MIT license in `LICENSE`. The historical one-line patch modifies `ggml-org/llama.cpp` source, which is MIT-licensed, copyright 2023–2026 the ggml authors. The patch retains source context only to apply to the pinned commit; its redistribution follows llama.cpp's MIT terms. The original copyright and license are retained in `third_party/llama.cpp-LICENSE`. The upstream source is obtained separately when following the build guide.

RoninMF developed and tested a launch-bounds correction independently on sm_60. laingcc's [llama.cpp PR #34667](https://github.com/ggml-org/llama.cpp/pull/34667) merged a broader correction first. This repository does not claim the fix as a novel upstream contribution. Window 6 qualification involved RoninMF engineering and Claude-operated test coordination. Documentation and maintenance here are AI-assisted, with human publication approval where stated.

No third-party model, binary, patch collection or benchmark log is bundled. Third-party GP100 optimization results mentioned in the research note are attributed as third-party findings and are not presented as our measurements.
