#!/data/data/com.termux/files/usr/bin/bash
# செந்தமிழ் மரபு + LeanCopilot — Android Termux-இல் (arm64).
# Lean / LeanCopilot glibc Linux பைனரிகள்; Termux bionic என்பதால் proot-distro Ubuntu உள்ளே இயக்குகிறோம்.
# © 2026 Thanushanthan Varnakulasingam. தொழில்நுட்ப உதவி: Claude (Anthropic).
set -e
pkg update -y && pkg install -y proot-distro git
proot-distro install ubuntu || true
proot-distro login ubuntu -- bash -lc '
  set -e
  apt-get update && apt-get install -y curl git build-essential cmake clang python3 ca-certificates
  [ -x "$HOME/.elan/bin/elan" ] || curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
  export PATH="$HOME/.elan/bin:$PATH"
  export CMAKE_POLICY_VERSION_MINIMUM=3.5   # CMake 4 உடன் CTranslate2 கட்டமைப்புக்கு
  [ -d "$HOME/Senthamil-marabu" ] || git clone https://github.com/thanu2008v-prog/Senthamil-marabu "$HOME/Senthamil-marabu"
  cd "$HOME/Senthamil-marabu/lean/copilot"
  lake update LeanCopilot
  lake build LeanCopilot
  export LD_LIBRARY_PATH="$PWD/.lake/packages/LeanCopilot/.lake/build/lib:$LD_LIBRARY_PATH"
  lake exe LeanCopilot/download
  lake build
  echo "முடிந்தது. பின்னர் ஒவ்வொரு முறையும்: export LD_LIBRARY_PATH=$PWD/.lake/packages/LeanCopilot/.lake/build/lib; lake env lean Mathiri.lean"
'
