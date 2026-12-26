#!/usr/bin/env bash
# SPDX-License-Identifier: BUSL-1.1
# See LICENSE. Run from the patched, staged tela-rocm source root.
set -euo pipefail
kit=$(cd "$(dirname "$0")" && pwd)
pin=98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6
tree=88e659ea869907ae305079c9ec69759b8e59610c
if [[ $(git rev-parse HEAD) != "$pin" || $(git write-tree) != "$tree" ]]; then
  echo "Expected the pinned checkout with gfx1151.patch applied using git apply --index" >&2
  exit 1
fi
git diff --exit-code --quiet || { echo "Unstaged source changes" >&2; exit 1; }
cmp "$kit/LICENSE" LICENSE
if [[ ${1:-} == --check-only ]]; then
  echo "Verified source tree $tree"
  exit 0
fi
[[ $(uname -sm) == "Linux x86_64" ]] || { echo "Requires Linux x86_64" >&2; exit 1; }
export ROCM_PATH=${ROCM_PATH:-/opt/rocm}
export HIP_PATH="$ROCM_PATH"
export HIP_DEVICE_LIB_PATH="$ROCM_PATH/amdgcn/bitcode"
export CXX="$ROCM_PATH/lib/llvm/bin/clang++"
export HIPCXX="$CXX" GPU_TARGETS=gfx1151
export PATH="$ROCM_PATH/lib/llvm/bin:$ROCM_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$ROCM_PATH/lib:$ROCM_PATH/lib/llvm/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CMAKE_PREFIX_PATH="$ROCM_PATH${CMAKE_PREFIX_PATH:+:$CMAKE_PREFIX_PATH}"
[[ -x $CXX && -d $HIP_DEVICE_LIB_PATH ]] || { echo "Incomplete ROCm SDK" >&2; exit 1; }
[[ -r /dev/kfd && -w /dev/kfd ]] || { echo "Check GPU device access" >&2; exit 1; }
b=build-gfx1151
mkdir "$b"
flags="-I$ROCM_PATH/include"
"$CXX" -std=c++20 -x hip --offload-arch=gfx1151 --rocm-path="$ROCM_PATH" \
  -DTELA_HIP=1 -Inative/hip/include -O2 "$kit/check.hip" -L"$ROCM_PATH/lib" -lamdhip64 -o "$b/check"
"$b/check"
cmake -S native -B "$b" -G Ninja -DTELA_HIP=ON -DTELA_TESTS=ON \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_HIP_ARCHITECTURES=gfx1151 \
  -DCMAKE_HIP_COMPILER_ROCM_ROOT="$ROCM_PATH" -DCMAKE_CXX_FLAGS="$flags" \
  -DCMAKE_HIP_FLAGS="$flags --rocm-path=$ROCM_PATH" \
  -DCMAKE_EXE_LINKER_FLAGS="-L$ROCM_PATH/lib -Wl,-rpath-link,$ROCM_PATH/lib"
tests=(kernels_linear_int8 conv3d_bf16_matrix vae_dec_attn video_vae_patch_and_conv3d kernels_flash kernels_attn_quad_overflow)
ninja -C "$b" -j "${JOBS:-4}" tela-cli "${tests[@]/#/test_}"
for t in "${tests[@]}"; do
  timeout 180 "$b/test_$t"
done
"$b/tela" --help
