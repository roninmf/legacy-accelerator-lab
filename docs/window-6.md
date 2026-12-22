# Dual P100 qualification, Window 6

Source: retained RoninMF/Claude Window 6 handoff of December 22, 2026. The private window manifest verified 319 files by SHA-256 during publication preparation. Those raw files are withheld because they contain infrastructure and operational detail. This page is a curated summary, not a substitute for the raw evidence.

The pinned llama.cpp base was `7b923e60af99239b876f33c192b736623ab573cf`, with a launch-bounds correction in the CUDA RMS normalization kernel. Two Tesla P100 GPUs (sm_60) ran 40 kernel cases total, 20 per card. The recorded worst operational numerical fraction was 0.339 and worst paired fraction 0.617 under the run's defined acceptance bounds; the receipt lists no numerical failures. Twelve Compute Sanitizer runs exited zero with zero reported errors. Four timed shapes showed fused versus unfused differences of +0.56% to +1.37%. These small differences are within this setup's evidence, not a general performance claim.

The dual-card Glimmer 30B Q4_K layer-split run recorded pp512 142.7, pp2048 211.0, and tg128 14.7 tokens/s at the initial depth. At 16,384 depth it recorded 125.5, 187.3, and 14.4 tokens/s. A 64K-context server test generated 42 tokens at 14.58 tokens/s, with about 8.3 and 8.5 GiB on the two cards. The output text was not retained, so this proves execution, not answer quality. No same-card unpatched end-to-end throughput exists because that path crashed.

The earlier Window 5 stopped before the kernel matrix because its receipt recheck compared Python tuples to JSON lists. Its forensic stage ran, but kernel qualification, sanitizer, benchmark and inference did not. Window 6 is the accepted run; Window 5 must not be counted as a pass.
