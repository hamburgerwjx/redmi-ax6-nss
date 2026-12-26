#!/usr/bin/env bash
# Ubuntu 24.04 x86_64
set -euo pipefail
sudo apt-get -q update
sudo apt-get -y -q install build-essential clang llvm lld libelf-dev flex bison \
  gawk gcc-multilib g++-multilib gettext git libncurses-dev libssl-dev python3 \
  python3-setuptools rsync swig unzip zlib1g-dev file wget curl patch subversion \
  libpython3-dev python3-pyelftools libgmp-dev libmpc-dev libmpfr-dev gperf \
  libtool autoconf automake bzip2 gzip xsltproc zstd libzstd-dev python3-venv \
  liblzma-dev libreadline-dev libxml2-utils device-tree-compiler jq squashfs-tools
