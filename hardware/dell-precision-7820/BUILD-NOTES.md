# The rest of the 7820 build

The P100 BAR fix is only one part of making an older workstation useful. This page records components that were actually present in the tested machine and gives read-only checks for your own build. It is a compatibility diary, not a parts list endorsed by Dell. Hardware changed over time; dates matter.

| Component | Observed configuration | Evidence and limit |
| --- | --- | --- |
| Platform | Precision 7820 Tower, BIOS 2.52.1, UEFI boot | September 2026 firmware run; BIOS and BAR result rechecked December 22, 2026. |
| Processors | Two Xeon Gold 6240, 18 cores per socket, 2 threads per core | Rechecked read-only December 29, 2026; Linux reported two NUMA nodes. Intel specifies DDR4-2933 capability for the processor, which is above this build’s observed memory speed. |
| Memory | Six 32 GB DDR4 DIMMs: 192 GB nominal at 2666 MT/s | Read-only SMBIOS inventory December 29, 2026. Linux reported 183 GiB usable. This supersedes the older 128 GB record and the earlier 196 GB report. Rank, vendor, channel balance and ECC error history were not checked. |
| Network | Dual-port Intel X520-family 10 GbE adapter, PCI ID `8086:154d` on both functions | Rechecked December 29, 2026: both functions bound to `ixgbe`; both interfaces reported link up at 10,000 Mb/s. Transceiver identity and actual throughput were not checked. |
| Compute | Two Tesla P100 PCIe 16 GB cards | Both inventoried October 2026; 16 GiB BAR1 on each confirmed read-only December 22. See [the BAR guide](README.md). |
| GPU cooling | Directed fans on an Aqua Computer controller with Linux temperature-based control and a separate cooling guard | Owner confirmation November 2026 and dual-fan idle telemetry October 12. The guard service was active December 29, but that read-only check did not identify the current controller, wiring, tachometers or curve. |
| GPU auxiliary power | Separate supply in the later dual-P100 configuration | Owner-confirmed November 2026. No cable pinout, switching or electrical validation is published. |

Dell's [7820 specification sheet](https://www.delltechnologies.com/asset/en-us/products/workstations/technical-support/Precision_7820_Tower_Spec_Sheet.pdf) lists 12 DIMM slots across two CPUs, up to six memory channels per CPU, with capacity and speed dependent on the processors and DIMMs. It also lists PCIe slot widths and graphics power limits for offered configurations. Our later dual-P100 arrangement used separate auxiliary power and should **not** be taken as proof that Dell supports that GPU/power combination. Intel's [Gold 6240 specifications](https://www.intel.com/content/www/us/en/products/sku/192443/intel-xeon-gold-6240-processor-24-75m-cache-2-60-ghz/specifications.html) describe what the processor supports, not the frequency or topology observed in this particular machine.

## CPUs and RAM: check what you actually have

Two identical processors and balanced RDIMMs make a sensible starting point, but the machine's firmware and OS decide the usable speed and NUMA layout. SMBIOS reported 2666 MT/s as both the module and configured speed on all six populated slots, below the processor’s published maximum; it is not a limit for every 7820. Do not infer installed memory speed from a DIMM label or CPU maximum. The October GPU inventory placed both P100s on the same NUMA node; that is a dated measurement, and slot changes can alter locality. A second GPU job still competes for power, airflow and memory bandwidth.

```sh
lscpu | grep -E 'Model name:|Socket\(s\):|Core\(s\) per socket:|Thread\(s\) per core:|NUMA node\(s\):'
free -h
numactl -H                         # if numactl is installed
sudo dmidecode -t memory           # inspect locally; redact serials before sharing
```

For a compatibility report, record the **total** installed RAM, module type, number of populated slots, observed speed and whether ECC errors are present. Do not post DIMM serial numbers or a full `dmidecode` dump. Dell's owner's manual on the [support page](https://www.dell.com/support/product-details/en-us/product/precision-7820-workstation/resources/manuals) is the reference for slot population and service steps; use the edition for your chassis and CPU generation.

## X520 networking: present is not the same as linked

The September machine exposed two functions with `8086:154d`, identified as an Intel Ethernet 10G 2P X520 adapter. Intel's [ixgbe driver records](https://github.com/intel/ethernet-linux-ixgbe/blob/main/pci.updates) identify that PCI ID, and Intel's [Linux driver guide](https://www.intel.com/content/www/us/en/support/articles/000005688/ethernet-products.html) covers the X520 family. A December 29 read-only check found both ports using `ixgbe` and reporting 10,000 Mb/s links. That still is **not** a throughput or optical-module qualification. SFP+ optics and DACs can be adapter-specific; verify the exact card revision and module support before buying cables.

```sh
lspci -Dnnk -d 8086:154d        # expect two functions; note driver in use
ip -br link                       # map PCI devices to interface names locally
ethtool -i YOUR_INTERFACE        # driver and firmware; usually ixgbe
ethtool YOUR_INTERFACE           # link mode and negotiated speed
```

If the card enumerates but has no link, check the port, transceiver/DAC, peer switch port and `ethtool` output before blaming the PCIe slot. If `lspci` sees it but no network interface exists, inspect the bound driver and kernel log. Do not publish interface MAC addresses, IP addresses or switch topology in an issue. The [Dell PCIe bus allocation note](https://www.dell.com/support/kbdoc/en-id/000146802/pcie-bus-allocation-in-dell-precision-5820-7820-7920-tower) discusses *bus numbers* for enumeration; it is a different resource from the P100's large BAR memory window.

## Fan control

Passive P100s need directed airflow. The tested machine used a separate GPU fan controller and a cooling guard; the physical setup and implementation were specific to that build. Short load checks and read-only idle observations are summarized in the [fan-control case study](FAN-CONTROL.md). No public controller or fan-service recipe is qualified for another 7820.
