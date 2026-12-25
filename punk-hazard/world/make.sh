#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p ../.work/shots
xcrun clang++ -std=c++20 -O3 -Wall -fobjc-arc -framework Foundation -framework Metal drift.mm -o ../.work/drift
