# Precision 7820: making room for a P100 BAR

A Tesla P100 can have 16 GB of VRAM and still fail to start because the workstation has not allocated a large enough PCIe address window for its BAR1 aperture. BAR1 is an addressable PCIe window, **not** the amount of physical VRAM. In one Precision 7820 Tower on BIOS 2.52.1, hidden 64-bit prefetchable MMIO (PFMMIO) firmware settings plus Linux PCI reallocation produced a 16 GiB, 64-bit prefetchable BAR1 assignment. The original September test had one P100 and a Quadro P1000. A read-only check on December 22, 2026 found two P100s, each with a 16 GiB Region 1 and 16,384 MiB BAR1. That is a dated observation, not a guarantee for another configuration.

This procedure changes two fields in an existing UEFI variable. It does **not** flash a modified BIOS image. A wrong variable, offset or value can stop the machine from POSTing. Recovery may require opening the case and clearing CMOS; a USB stick cannot help if firmware will not boot. These are observations from one machine, not a Dell-supported setting or a recipe for the 5820, 7920, or another BIOS release.

For the rest of the workstation—CPUs, RDIMMs, the X520 NIC and fan control—see [build notes](BUILD-NOTES.md) and the [cooling case study](FAN-CONTROL.md). If something fails, start with [read-only troubleshooting](TROUBLESHOOTING.md) before touching firmware.

## What was verified

The tested firmware was Dell BIOS **2.52.1** in UEFI boot mode. The original PCIe resource allocation could not place the P100's large BAR1. The observed variable was `SocketCommonRcConfig-4402ca38-808f-4279-bcec-5baf8d59092f`: 118 bytes in Linux efivarfs, consisting of four attribute bytes (`07 00 00 00`) and 114 data bytes. Offsets below are into the **data**, not the efivarfs file. The [Linux efivarfs documentation](https://docs.kernel.org/filesystems/efivarfs.html) explains that four-byte header.

| Field | Data offset | Width | Observed before | Verified after |
| --- | ---: | ---: | ---: | ---: |
| `MmiohBase` | `0x00` | 2 bytes, little-endian | `0x0000` | `0x0200` |
| `MmiohSize` | `0x04` | 2 bytes, little-endian | `0x0000` | `0x0004` |

The initial full efivarfs SHA-256 was `6a44021f314255a5235496fe8c9e8e46b42e10f954b3b4cacdb4b77b0efee8ca`; after the UEFI-shell write it was `92618e60ade4e536ab96026b284fd0e4869d6024fe14bc9de3ec375574544128`. The latter began `07 00 00 00 00 02 00 00 04 00`. These hashes identify the historical captures, not values your machine must reproduce across unrelated variable bytes. Linux was booted with `pci=realloc=on`; the discarded `hpmmioprefsize` experiment was absent. Firmware settings and Linux reallocation were both present in the accepted boot, so the record does not isolate which alone is sufficient.

The original September postboot capture showed `Region 1: Memory at 38c000000000 (64-bit, prefetchable) [size=16G]` and NVIDIA driver binding on the P100. A later October inventory confirmed two operational Tesla P100 PCIe 16 GB cards. On December 22, 2026, a separate **read-only** check of the same model and BIOS found both cards bound to `nvidia`, with these sanitized results:

```text
P100 A  Region 1: 64-bit prefetchable [size=16G]  BAR1 Total: 16384 MiB  VRAM: 16384 MiB
P100 B  Region 1: 64-bit prefetchable [size=16G]  BAR1 Total: 16384 MiB  VRAM: 16384 MiB
SocketCommonRcConfig: 118 bytes; attributes 07000000; data fields 0x0200 / 0x0004
Linux command line: pci=realloc=on
```

The October inventory alone did not establish paired BAR1 allocation; this later check does. No firmware setting or service was changed for the check.

## Prepare before changing anything

Check the model and BIOS version locally (`sudo dmidecode -s system-product-name` and `sudo dmidecode -s bios-version`). If they differ from Precision 7820 Tower / 2.52.1, **stop**. Check that the system boots in UEFI mode and has the exact variable GUID above. On Linux, run `sudo python3 inspect-efivar.py`; it reads and classifies the variable without writing. An unknown size, attributes, identity or field value is a stop, not an invitation to try another offset.

Save the full variable bytes and a hash to removable media before any write. For example, after mounting your own removable filesystem, set `BACKUP_DIR` to its mount point and use the exact variable filename below. Keep the backup private; it may contain machine-specific settings. A backup file is evidence and a recovery reference, **not** something to write back wholesale through efivarfs.

```sh
BACKUP_DIR=/path/to/your/mounted/removable/media
var=/sys/firmware/efi/efivars/SocketCommonRcConfig-4402ca38-808f-4279-bcec-5baf8d59092f
sudo cp -- "$var" "$BACKUP_DIR/SocketCommonRcConfig.before.bin"
sudo sha256sum "$BACKUP_DIR/SocketCommonRcConfig.before.bin"
sudo python3 inspect-efivar.py
```

Have physical access, a known working display path, the [Dell 7820 owner's manual](https://www.dell.com/support/product-details/en-us/product/precision-7820-workstation/resources/manuals), and a plan for CMOS/NVRAM recovery before proceeding. Finish ordinary BIOS setup first. Dell's [Precision 7820 driver and firmware page](https://www.dell.com/support/product-details/en-us/product/precision-7820-workstation/drivers) is the source for official firmware; no Dell image is included here. This guide does not authorize a BIOS update.

## Linux PCI reallocation

The accepted boot included `pci=realloc=on`. On Ubuntu with GRUB, first back up the current GRUB configuration and note the current kernel command line (`cat /proc/cmdline`). If you choose to test the same setting, put `GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT pci=realloc=on"` in a **new, uniquely named** file under `/etc/default/grub.d/`, run `sudo update-grub`, and inspect the generated configuration before a planned reboot. This changes the next Linux boot, not the UEFI variable. Confirm `pci=realloc=on` in `/proc/cmdline` afterward. To roll back that part, remove only the file you created, rerun `sudo update-grub`, reboot at a controlled time, and verify `/proc/cmdline` again. Other distributions need their own bootloader procedure. The retained record does not show that this flag alone fixes the BAR issue.

## UEFI-shell steps

The three `.nsh` scripts here are byte-for-byte copies of the verified historical scripts. Their SHA-256 values are in [PROVENANCE.md](PROVENANCE.md). They require [pbatard UEFI Shell 26H1](https://github.com/pbatard/UEFI-Shell/releases/tag/26H1) and [datasone setup_var.efi 0.3.1](https://github.com/datasone/setup_var.efi/releases/tag/0.3.1). Download those utilities from their publishers, check their hashes against the provenance note, and place them beside the scripts on bootable UEFI media. We do not redistribute either binary. `read-mmio.nsh` is read-only. `write-mmio.nsh` pauses before writing and reads back afterward, but it does **not** enforce the platform checks itself; do not run it without the preparation above. `restore-mmio.nsh` writes the historical `0x0000`/`0x0000` baseline and is safe only if those were *your* saved starting values.

Boot the removable media via F12 and choose its UEFI entry. Locate its `fsN:` mapping, run `read-mmio.nsh`, and compare both values to the saved Linux read. Only when identity, layout, baseline and recovery access all match, run `write-mmio.nsh`. The command uses `--write_on_demand` to set `SocketCommonRcConfig:0x00(2)=0x0200` and `:0x04(2)=0x0004`; readback must show those exact values. The script does not reboot. Exit the shell and boot Linux directly. On the historical system, entering F2 and applying BIOS settings afterward could clear the values; check again after any BIOS change or update.

## Check the result and recover

On Linux, rerun the read-only inspector. Use `lspci -Dnn | grep -i '10de:15f8'` to discover each P100 by PCI ID; bus addresses can change. For each resulting BDF, run `lspci -vv -s "$BDF"` and inspect `Region 1` for a 64-bit prefetchable 16G assignment and `Kernel driver in use: nvidia`. Then run `nvidia-smi --query-gpu=name,pci.bus_id,memory.total,temperature.gpu,power.draw --format=csv` and `nvidia-smi -q | grep -A4 "BAR1 Memory Usage"` and check *each* card. Capture kernel AER/NVRM/Xid messages and confirm ordinary workloads still function. The historical representative output is above; your addresses and temperatures will differ. Do not confuse `memory.total` with `bar1.memory.total`.

If Linux boots but allocation or driver binding fails, stop and use the backup to diagnose; do not repeatedly toggle hidden fields. If you need to undo the trial and your own saved baseline was exactly `0x0000`/`0x0000`, boot the UEFI shell and run `restore-mmio.nsh`, verify readback, then recheck Linux. If the baseline differed, **do not run that restore script**; obtain a machine-specific recovery plan. If the machine will not POST, the shell cannot run. Use Dell's documented CMOS/NVRAM recovery procedure from the owner's manual with physical access or seek qualified service. A variable backup alone does not guarantee recovery.

P100s also need appropriate auxiliary power and directed airflow; a BAR fix cannot solve either. Check the card and chassis electrical specifications, cable suitability and thermal monitoring for your build. The historical system's later dual-P100 arrangement used separate auxiliary power and directed fans, but those choices are not universal wiring instructions. Watch temperatures and power during a bounded first workload and stop on faults.
