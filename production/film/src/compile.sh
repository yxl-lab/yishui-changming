#!/bin/bash
set -euo pipefail
mkdir -p work
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal src/scope.mm -o work/scope
