#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.."
root=$PWD
profile=${1:-all}
case "$profile" in all|selected) ;; *) exit 2;; esac
mkdir -p work/logs
if [[ -e work/tree ]]; then
  echo "Use a fresh working directory or move work/tree aside." >&2
  exit 1
fi
mkdir work/tree
cd work/tree
git init -q
while read -r name rev url; do
  [[ $rev =~ ^[a-f0-9]{40}$ && $url == https://github.com/*.git ]]
  if [[ $name == source ]]; then
    git remote add origin "$url"
    git fetch -q --depth=1 origin "$rev"
    git checkout -q --detach "$rev"
    test "$(git rev-parse HEAD)" = "$rev"
  else
    printf 'src-git %s %s^%s\n' "$name" "$url" "$rev" >> feeds.conf
  fi
done < "$root/sources.lock"
python3 "$root/scripts/wifi.py"
./scripts/feeds update -a
while read -r name rev url; do
  [[ $name == source ]] && continue
  test "$(git -C "feeds/$name" rev-parse HEAD)" = "$rev"
done < "$root/sources.lock"
./scripts/feeds install -a
# The mutually exclusive Mihomo variants create a Kconfig cycle on this branch.
if [[ -L package/feeds/nikki/mihomo-alpha ]]; then
  unlink package/feeds/nikki/mihomo-alpha
fi
# Resolve the target alone before applying the recipe, using identical feeds.
grep -E '^CONFIG_TARGET_qualcommax(_ipq807x(_DEVICE_redmi_ax6-stock)?)?=y$' "$root/ax6.config" > .config
test "$(wc -l < .config)" -eq 3
make defconfig
cp .config ../logs/board-default.config
resolve_profile() {
  local profile=$1
  cp "$root/ax6.config" .config
  cat "$root/$profile.config" >> .config
  if [[ $profile == selected ]]; then
    echo '# CONFIG_ALL_KMODS is not set' >> .config
  fi
  make defconfig
  if [[ $profile == all ]]; then
    # Keep the board's radio stack. Avoid compiling optional drivers for
    # unrelated Wi-Fi cards, including the incompatible ath10k SDIO variant.
    sed -i '/^# Wireless Drivers$/,/^# end of Wireless Drivers$/s/^\(CONFIG_PACKAGE_kmod-.*\)=m$/# \1 is not set/' .config
  fi
  sed -i 's/^CONFIG_KERNEL_WERROR=y$/# CONFIG_KERNEL_WERROR is not set/' .config
  make defconfig
}

resolve_profile selected
if [[ $profile == all ]]; then
  cp .config ../logs/selected.config
  resolve_profile all
fi
mkdir -p files/etc/uci-defaults
# Nikki has no matching directory on the official mirror. Keep distribution
# userspace indexes, but exclude target/kernel feeds built against a different ABI.
cat > files/etc/uci-defaults/zz-ax6-feeds <<'END'
#!/bin/sh
f=/etc/apk/repositories.d/distfeeds.list
[ -f "$f" ] || exit 1
sed -i -e '\|/targets/|d' -e '\|/nikki/packages.adb|d' "$f"
END
chmod 0755 files/etc/uci-defaults/zz-ax6-feeds
./scripts/diffconfig.sh > ../logs/diffconfig.txt
cp .config ../logs/expanded.config
echo "$profile" > ../logs/profile.txt
python3 "$root/scripts/check.py" "$profile"
python3 "$root/scripts/compare.py"
