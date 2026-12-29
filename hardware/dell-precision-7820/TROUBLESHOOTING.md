# Read-only checks before reaching for a firmware tool

A missing GPU, an unassigned BAR, a driver failure and a hot card are different failures. The quickest way to make the problem harder is to change hidden firmware values before finding out which one you have.

| What you see | Check first | What the result means |
| --- | --- | --- |
| P100 absent from `lspci` | Physical seating, slot, auxiliary power, BIOS PCIe enumeration | Linux cannot assign a driver to a device it cannot see. BAR commands are premature. |
| P100 visible, Region 1 missing or unassigned | `lspci -vv -s BDF`, root-bus resources, kernel PCI allocation messages, `/proc/cmdline` | This is a PCI resource-allocation case. The [compatibility note](README.md) records one tested result but does not provide a firmware modification procedure. |
| Region 1 is 16G, but `nvidia-smi` cannot see the card | Kernel driver binding, module errors, driver/device support | The address window exists; investigate the driver without repeating the firmware write. |
| 16 GB VRAM reported, BAR1 smaller or absent | Inspect Region 1 and NVIDIA BAR1 output separately | VRAM capacity and the PCIe BAR aperture are different quantities. |
| X520 visible, but no link | `lspci -nnk`, `ethtool`, optical module/DAC, peer port | Enumeration alone does not prove a compatible link or 10 Gb/s throughput. |
| Fans spin, but a P100 overheats | Fan-to-card mapping, sensor input, RPM under load, exhaust path | Fan motion alone does not prove useful airflow or a working control guard. |
| POST fails after a firmware change | Stop; use Dell's service-manual CMOS/NVRAM recovery path | UEFI-shell restore is unavailable until the machine can boot. |

On Linux, start with `lspci -Dnn`, `lspci -vv -s BDF`, `nvidia-smi -L`, `nvidia-smi -q`, `cat /proc/cmdline`, and `journalctl -k -b` filtered for PCI, AER and NVIDIA errors. Use `lspci -Dnnk -d 8086:154d` for the historical X520 card. Read the [build notes](BUILD-NOTES.md) for CPU, RAM, NIC and cooling checks. Commands that only *read* state can still print serial numbers, addresses or internal paths; redact those before posting logs.

Dell's [PCIe Bus Allocation article](https://www.dell.com/support/kbdoc/en-id/000146802/pcie-bus-allocation-in-dell-precision-5820-7820-7920-tower) addresses the finite set of PCI bus numbers. That setting does not itself describe the size of a GPU's 64-bit prefetchable BAR window. A BIOS menu labeled “PCIe” is not enough reason to assume it solves this particular problem.

If you open an issue, the useful minimum is: exact 7820 model and BIOS version; CPU count/model; RAM total and module type; PCI IDs for GPU and NIC; Linux kernel and driver versions; sanitized Region 1 lines for each GPU; whether `pci=realloc=on` is present; exact failure stage; and what you have already tried. Include temperatures and fan RPM for cooling reports. Leave out service tags, serials, MAC/IP addresses, credentials and private network layout. State whether a result is measured or inferred, and whether the machine has one P100 or two.
