# Source and redistribution notes

The three scripts are unchanged copies from the historical `DELL_7820_P100_MMIO_PATCH_PACKAGE_v1.0.2/source-uefi/` package, prepared September 27, 2026. Its `SHA256SUMS` verified all nine listed files during review. The requested June/July working notes and the separate prepared USB directory were not located in the current local paths or targeted succession search. The September source package is the earliest complete, checksum-verified script set recovered for this review. The earlier `README.txt` still called the fields proposed; `README_CORRECTED.md` records the later controlled write/readback. The original package remains in its private custody; only these three plain-text scripts were copied here.

| Script | SHA-256 |
| --- | --- |
| `read-mmio.nsh` | `8590b17ea55ac1a228e745f879de2437618bcba090595dc6e43357dbf5a9592d` |
| `write-mmio.nsh` | `a636857bd0d1fb44d29578413ad574492db619e48f38a1c6a56b55c6c30544ad` |
| `restore-mmio.nsh` | `635de2b26db8dce38942cb9c328260a9643be55f57b375f58c78e8b85b877f46` |

The retained handoff also records the before/after variable hashes, data bytes, and September single-P100 16G BAR assignment. October records confirm later dual-P100 operation but do not prove simultaneous 16G BAR1 allocation on both cards. A separate read-only live check on December 22, 2026 verified BIOS 2.52.1, the variable layout/values, `pci=realloc=on`, NVIDIA binding, and 16G Region 1 / 16384 MiB BAR1 on each of the two P100s. This live check did not change firmware or production configuration. The September receipts remain historical evidence of the original procedure. This repository does not include private logs, host identifiers, EFI binaries or firmware images.

The historical UEFI Shell 26H1 `shellx64.efi` SHA-256 was `4ea080ddd576117cd04f5c02d16712ea5d9249c0752214d8e4055e460d7b11e0`. The historical `setup_var.efi` 0.3.1 SHA-256 was `cbe5777b61276d3f3506a28b34845326e92f6c171bff59177e3912fe20f49840`. Download from the linked publishers in the guide and verify before use. UEFI Shell has its own upstream license, and setup_var.efi identifies Apache 2.0; rather than bundling their binaries or resolving all redistribution obligations here, we link to them. Dell firmware is proprietary and must come from Dell.

The scripts themselves were prepared for RoninMF from the original engineering work and are published under this repository's MIT license. They call the third-party utility but contain no code from it. The read-only Python inspector is new public code and was checked offline only; it has not been run against a live 7820 as part of this publication.

## Fan-control expansion

The owner supplied a separate fan-control draft on December 29, 2026 (SHA-256 `037fa6aa0a44a10aba346e26dbeeb75d1dfd224e71aaf587f832699c0cebf6ed`). Its before/after and six-minute-load figures are identified as draft-reported observations in [FAN-CONTROL.md](FAN-CONTROL.md); raw receipts for those tests were not included in the public repository. A read-only shell check the same day independently observed Dell `dell_smm` fan channels 1–4, manual PWM 255/255/128/128, RPM 6309/6196/734/1083, two P100 temperatures of 34/38°C, and an active cooling guard. No PWM, BIOS setting, service or workload was changed. The draft's generic root fan service and host-specific controller were not redistributed because they are not independently qualified for another machine.
