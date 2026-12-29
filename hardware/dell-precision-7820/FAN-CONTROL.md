# Cooling a 7820 with passive P100s

A P100 PCIe card has no fan of its own. In this 7820, the original tower airflow did not respond to GPU temperature the way a passively cooled accelerator needs. The repair used three different control paths: Dell BIOS settings for chassis fans, Linux `dell_smm_hwmon` for the Dell CPU and PCIe fan channels, and a separate Aqua Computer controller for fans aimed at the GPUs. The software was developed with Claude assistance; the physical wiring and safety checks were specific to this machine.

This is an engineering case study, **not a drop-in fan service**. The supplied draft includes a simplified Python service that was syntax-checked but not tested on other hardware. It is intentionally not bundled here: it assumes fan numbers, sensor availability, root access and a safe fallback that another 7820 may not have.

## Know which fan is yours

The draft reports two CPU fans on Dell channels 1 and 2, a PCIe intake fan on channel 3, and a fourth Dell fan channel. Chassis fans over the CPU/RAM area were adjusted in BIOS but were not exposed to Linux in that setup. The add-on GPU fans were separate again. Do not infer fan-to-device mapping from channel numbers on your machine; verify airflow, tachometers and sensor placement first.

A **read-only December 29, 2026 snapshot** on the tested 7820 found `dell_smm` in manual mode on channels 1–4. These were the reported values at that moment:

| Dell channel | PWM value | Tachometer |
| --- | ---: | ---: |
| CPU fan 1 | 255 | 6,309 RPM |
| CPU fan 2 | 255 | 6,196 RPM |
| PCIe intake fan | 128 | 734 RPM |
| Fourth Dell channel | 128 | 1,083 RPM |

The two P100s reported 34°C and 38°C in that idle snapshot. The separate cooling guard was active. This check did not measure Aqua fan speed, prove the current BIOS profile, exercise a load, or test what happens if a controller fails. Earlier accepted October receipts did observe the separate directed GPU fans around 8,000 RPM at idle; those are dated readings from a different configuration point.

Read-only checks on your own Linux system:

```sh
for f in /sys/class/hwmon/hwmon*/name; do echo "$f: $(cat "$f")"; done
# After identifying the exact dell_smm hwmon directory:
cat /sys/class/hwmon/hwmonX/fan{1,2,3,4}_input
cat /sys/class/hwmon/hwmonX/pwm{1,2,3,4}_enable
cat /sys/class/hwmon/hwmonX/pwm{1,2,3,4}
nvidia-smi --query-gpu=name,temperature.gpu,power.draw --format=csv
```

`hwmonX` changes across boots. A PWM command is not proof that a fan spins: check tachometer RPM and temperature trend too. Some fans and probes may not appear in `hwmon` at all.

## What the experiments suggest

The supplied draft describes a before/after CPU test: package temperatures near 69/71°C at idle under the previous automatic profile, then 37/44°C after BIOS Performance/custom fan settings and full CPU-fan command. The BIOS and Linux changes happened together, so their separate contributions were **not measured**. The draft reports a 30-second duty-cycle CPU load after the change; that is not a sustained CPU thermal qualification.

Its six-minute dual-P100 run reports peaks of 63°C and 69°C at roughly 98% GPU utilization, with the second card still rising slowly when the run ended. The PCIe fan moved from about 735 RPM at half command to about 3,000 RPM at full command, and the separate GPU fans reached roughly 14,500–14,900 RPM. Ambient temperature and calibrated acoustic levels were not recorded. The raw receipts for this particular draft test are not in this public repository, so treat these numbers as **draft-reported observations**, not independently replayed benchmarks.

The design used a two-step PCIe intake choice: half command during cooler conditions, full command as the hottest monitored GPU or NIC module approached the higher threshold, with hysteresis to avoid rapid switching. Invalid or stale temperatures, refused writes and low tachometer readings were meant to force full speed. The companion GPU-fan controller had its own temperature curve and health guard. Exact thresholds and idle floors changed during engineering; they are not a universal recipe. A separate October single-P100 test reached 66°C at about 228 W after roughly three minutes of high utilization and was still warming near the end. Neither test establishes thermal equilibrium for all-day work.

## What failed, and what to check before changing control

The draft says Dell userspace SMBIOS thermal tools were blocked by the kernel on this BIOS; a kernel-filter bypass was considered and rejected. It also reports no usable ACPI platform profile, and only coarse half/full states for the Dell PCIe fan. Those observations were not repeated in the December read-only check and may vary with kernel and BIOS. Do not disable a kernel safeguard just to force a fan token through.

Before any new control software, map each fan and probe, check electrical limits of the fan header/controller, and establish a safe state on process crash, reboot, stale sensor data and controller disconnect. With `dell_smm`, changing manual mode for one fan can affect the mode of the others. If a custom controller stops, return Dell fans to BIOS automatic control and **verify temperatures and RPM before resuming GPU work**. A fail-safe cannot depend solely on the process that might fail. Keep a separate thermal cutoff around the workload itself, and do not bypass it to test a curve.

The chassis fans in this case were set through BIOS because they were not visible to Linux. A BIOS setting change and a fan-service restart are maintenance events: stop heat-producing jobs first and have a recovery path. The draft also records a transient timing race in a cooling status check during service reload; that was treated as a fault rather than ignored. The useful lesson is to make health checks tolerant of clock sampling order while still failing closed on stale or missing data.

Open points for a reader's build: exact fan headers and wiring, whether a 10 GbE module reports temperature, controller current limits, closed-case airflow, and sustained thermal behavior. The [7820 build notes](BUILD-NOTES.md) cover CPU, RAM and X520 verification; the [BAR guide](README.md) covers PCIe allocation. [liquidctl's QUADRO guide](https://github.com/liquidctl/liquidctl/blob/main/docs/aquacomputer-quadro-guide.md) explains a public Linux monitoring interface, but it is not the controller implementation tested here.
