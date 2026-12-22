# GP100 optimization research

GP100 has strong native FP16 arithmetic but lacks the DP4A path used by later integer kernels. Third-party GP100 FP16 matvec patches report gains on other models; those are third-party findings, not RoninMF measurements. Source review indicates one candidate path handles plain Q4_K matrices but excludes expert-indexed `MUL_MAT_ID` and Q4_0. That makes coverage for Glimmer plausible and coverage for a Q4_0 mixture-of-experts model incomplete. Neither path has been qualified here.

Next experiments are an isolated stock-versus-candidate build on identical source, CPU backend operation tests, sm_60 register and spill inspection, and numerical/sanitizer checks before any throughput comparison. Extending an FP16 path to Q4_0 expert matvec is an engineering objective, not an achieved optimization. No projected token rate is presented as a benchmark.
