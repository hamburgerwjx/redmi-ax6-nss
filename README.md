# Redmi AX6 NSS

[繁體中文](README.zh-Hant.md) · [Build history](../../actions/workflows/build.yml) · [Prereleases](../../releases)

An experimental ImmortalWrt build recipe for **Redmi AX6** with Qualcomm NSS, Nikki, Mihomo and Tailscale. A small configuration and a list of pinned commits are enough to rebuild it. No private package server is required.

**Hardware status: untested.** The only profile is `qualcommax/ipq807x` → `redmi_ax6-stock` (board ID `redmi,ax6-stock`). Check that your bootloader, UBI layout and available rootfs space match this profile. The upstream board uses a partition map supplied by the device. A matching model name alone is insufficient. Never use this recipe for AX6S, AX6000, another layout or first installation from OEM firmware.

## First login over Ethernet

On a clean installation, both profiles generate disabled Wi-Fi access points without a preset key. Connect to a LAN port with Ethernet, use DHCP and open the router's LAN address (normally `http://192.168.1.1`). Set the root password, then configure the country, SSID, encryption and a unique key for each band before enabling Wi-Fi.

The [build script](scripts/wifi.py) changes the new-interface template in the pinned `wifi-scripts` source. It leaves recognized radios with saved settings alone. Check both bands after an upgrade. Reinstalling an unmodified upstream `wifi-scripts` package can restore its defaults for newly discovered interfaces. The build verifies the generator inside the final SquashFS image.

## Build on GitHub

1. Fork this repository, enable Actions and open **Build Redmi AX6 NSS**.
2. Select **Run workflow** on main. Select **configure only** to preview the expanded config without compiling.
3. Keep **all** (default) to build the firmware and a broad archive of additional kernel modules. This excludes optional drivers for unrelated Wi-Fi cards. Choose **selected** to build just the board packages, configured packages and their dependencies. Unavailable modules and dependency conflicts can still limit coverage. A failed build never silently changes profiles.
4. Download the matching image and package archive from the successful run. The release switch optionally publishes a numbered prerelease from main. Workflow logs and artifacts in a public repository are public.

## Build on Linux

Use a fresh checkout on an x86_64 Ubuntu 24.04 host with a case-sensitive filesystem. Budget at least 50 GiB of free space for an initial full build. Run the compiler as an unprivileged user.

```sh
scripts/dependencies.sh
scripts/prepare.sh
scripts/build.sh
(cd dist && sha256sum --check SHA256SUMS)
```

Running `scripts/prepare.sh` without arguments selects `all`. Use `scripts/prepare.sh selected` to skip the broad module archive.

The dependency installer uses sudo. Only the disposable GitHub runner frees space by removing preinstalled toolchains. For a new build, move the previous work and dist directories aside. The pinned mac80211 SDIO variant has an incompatible ath10k API call. The build checks that this variant is disabled and that ath11k NSS remains enabled. The source archive cache is separate from the build output. Pinned sources help repeat a build, but generated signing keys and timestamps can change its bytes.

## What is included

- Qualcomm NSS firmware, datapath, ECM, ath11k NSS support, firewall4, dnsmasq-full and zram.
- Nikki with the stable Mihomo core, TPROXY and TUN dependencies. Supply your own profiles and access controls locally. Nikki is initially disabled.
- Tailscale with a LuCI page, WireGuard tools and LuCI support. No account, exit node, subnet routes or public proxy are provisioned.
- Both profiles include kernel TLS (`kmod-tls`), QCA multicast snooping (`kmod-qca-mcs`) and PPP over L2TP kernel support (`kmod-pppol2tp`). An L2TP service requires additional software and configuration.
- LuCI, ubus and rpcd modules. Access policies and service credentials are site-specific and must stay outside this repository.

### Compare with board defaults

Download the `config-*` artifact even on a configure-only run. `board-default.config` resolves just the AX6 target with the same pinned sources and feeds. Compare `packages-default.txt` with `packages-profile.txt`, or read `packages-added.txt` and `packages-removed.txt` for the differences. These lists cover package selections marked `y` after dependency resolution. Check the built image's manifest for the final installed packages.

### Customization

Edit [ax6.config](ax6.config) to change preinstalled packages for both profiles. Each `all` run also resolves `selected` and checks that both select the same image packages before compiling. The chosen profile adds [all.config](all.config) or [selected.config](selected.config). At the package level, `y` puts a package into the image and `m` requests a separate package. Update [sources.lock](sources.lock) deliberately. Review the pinned board DTS, upgrade script, kernel version and package dependencies when changing sources. The validation list in [check.py](scripts/check.py) defines required features.

## Packages and upgrades

- Verify **SHA256SUMS** before using the files. Keep the image together with its manifest, source lock, build metadata, expanded config and **packages.tar.gz**. Check **packages.txt** for the exact package inventory.
- This recipe uses APK. Keep signature verification enabled. The official rolling userspace feeds may move ahead of this build. Review dependencies before installation. The first-boot script removes target-specific and unofficial Nikki indexes from the generated feed list.
- For extra kernel modules, extract the archive on your computer, copy the matching signed APKs and dependencies to temporary storage on the router and install them together with `apk add /tmp/<package>.apk` using actual filenames. Never mix builds, reuse old IPKs or bypass dependency checks.
- A verified build checks the profile, image metadata, archive structure, manifest and, for the all profile, an optional module. The 90 MiB limit is a conservative filter. It cannot validate NAND geometry, free UBI blocks, bootloader compatibility, wireless performance or working NSS acceleration.
- Before flashing, inspect `ubus call system board`, `cat /proc/mtd`, the boot environment and `sysupgrade -l`. Save an encrypted backup, previous image and tested wired recovery procedure. Use `sysupgrade -T /tmp/<image>.bin` with the actual image name. Stop on any mismatch. Do not force an upgrade or assume dual-slot rollback.
- Hardware checks include Ethernet, both Wi-Fi bands, DHCP, DNS and NSS counters. Avoid combining independent flow offload engines. Software package checks alone cannot establish acceleration.

## Credits and licensing

Based on [VIKINGYFY/immortalwrt](https://github.com/VIKINGYFY/immortalwrt/tree/main), with the [fightroad AX6 recipe](https://github.com/fightroad/AX6-OpenWRT) as a reference and [OpenWrt Nikki](https://github.com/nikkinikki-org/OpenWrt-nikki) for Mihomo integration. Thanks to the OpenWrt, ImmortalWrt and Qualcomm NSS communities. This is an independent community build.

The original recipe files are MIT licensed. Upstream code, packages and firmware blobs retain their respective licenses. Review redistribution and corresponding-source obligations before sharing built images.
