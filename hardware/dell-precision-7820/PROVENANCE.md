# Evidence and publication boundary

The original firmware engineering package remains in private custody. Its checksum roster was verified during the initial review, and a controlled September 2026 run recorded successful single-P100 BAR allocation on Dell BIOS 2.52.1. Later inventory confirmed two P100s, and a read-only December 2026 check confirmed a 16 GiB BAR1 assignment on each. These observations do not establish portability to another BIOS version or workstation.

The earlier public version of this directory included machine-specific firmware scripts and configuration fields. They were removed from the current public tree after the owner tightened the publication boundary. Public compatibility notes now contain measured outcomes and read-only checks. The historical Git commits remain a separate exposure until GitHub history is addressed; a current-file deletion does not erase copies already fetched.

A fan-control draft supplied in December 2026 is treated as a source of **draft-reported** short-run observations. A same-day read-only check confirmed that the machine exposed Dell fan channels and that the cooling guard was active. The public [fan case study](FAN-CONTROL.md) omits executable controller code and machine-specific control settings. No Dell firmware image or third-party EFI binary is redistributed.
