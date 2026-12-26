# Radeon 8060S 向け gfx1151 パッチと Linux での再現手順

[English](README.md) · [測定記事](../README.ja.md) · [パッチ](gfx1151.patch) · [ライセンス全文](LICENSE) · [チェックサム](SHA256SUMS)

**この改変版には BUSL-1.1 が適用されます。** Tela © 2026 ScrapeGraphAI Inc.（Sfumato AI）。[renatofrlopes/tela-rocm の 98c0c64](https://github.com/renatofrlopes/tela-rocm/tree/98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6) を nabe2030 が改修しました。複製や再配布の際はライセンス全文と元の権利表示を保持してください。改変、再配布、非本番利用は許諾されています。本番利用には条件と除外事項があります。[対象版の原文](https://github.com/renatofrlopes/tela-rocm/blob/98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6/LICENSE) に記載の変更日は2030年12月7日、変更後のライセンスは Apache-2.0 です。[モデルの利用条件](https://huggingface.co/MiniMaxAI/MiniMax-H3)や第三者のライセンスは別途確認してください。重み、SDK、バイナリ、生成動画は含みません。

**このパッチは Linux の gfx1151 専用です。** 108.12秒の測定に使った8ファイルの変更を収録しています。Windows 用プロファイラをビルドから外し、gfx12 と共通の INT8 行列積と Attention を書き換えています。Windows、CUDA、他の GPU で使うソースとは分けてください。FP16・BF16 と符号混在を含む INT8 演算、畳み込み、W4A8 にも対応しました。SeedVR2 のコンパイル用に Linux 向けの placement new/delete を追加しましたが、SeedVR2 の推論は未検証です。

## 1. GPU 環境を用意する

x86-64 Linux の独立した GPU コンテナで /dev/kfd とレンダーノードを使用できるようにし、Radeon 8060S を1基だけ見せます。rocminfo などで gfx1151 を確認してください。測定機はメモリ128 GBの共有メモリ機です。GPU の使用量だけでは必要な総メモリを見積もれません。モデル約40 GiBに加え、SDK、ビルド、変換済み重みのキャッシュ1個あたり13.88 GiBの作業場所が必要です。測定時はキャッシュ2個を含めて約42 GiBの作業領域を使いました。余裕を持たせてください。

Bash、Git、CMake 3.28 以上、Ninja、Python 3.11 以上、coreutils、GCC 15 の C++ 開発環境、libx264 と AAC が使える FFmpeg、ffprobe を用意します。測定時は Linux ROCm SDK 10.2.0、Clang 24、HIP ランタイム、デバイス用ビットコード、hipBLAS、hipBLASLt、hipCUB とそれぞれの CMake 設定を使いました。SDK は AMD の core、devel、libraries、device-gfx1151 の4つの wheel から構成しました。開発用リンクを解決済みの SDK を空白のないパスに用意してください。測定時のコンテナでは GCC の配置先を変更していました。公開スクリプトは標準位置の C++ ヘッダーとライブラリを前提とし、ホストへのインストールは行いません。

## 2. ソースを取得してパッチを検査する

空の作業ディレクトリで Bash を使います。実行前にパッチとスクリプトを確認してください。

```bash
set -euo pipefail
git clone --depth 1 https://github.com/nabe2030/tela.git report
KIT="$PWD/report/experiments/ryzen-ai/gfx1151"
(cd "$KIT" && sha256sum -c SHA256SUMS)
git init engine
cd engine
git remote add origin https://github.com/renatofrlopes/tela-rocm.git
pin=98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6
git fetch --depth 1 origin "$pin"
git checkout --detach "$pin"
git apply --index --check "$KIT/gfx1151.patch"
git apply --index "$KIT/gfx1151.patch"
bash "$KIT/build.sh" --check-only
```

最後のコマンドがコミット、ステージ済みツリー、追跡対象ファイル、元のライセンスを確認します。期待するツリーは `88e659ea869907ae305079c9ec69759b8e59610c` です。パッチをステージしたまま次に進みます。検査に失敗したら新しい作業コピーでやり直してください。

## 3. ビルドと演算試験

```bash
export ROCM_PATH=/opt/rocm  # adjust to the prepared SDK
export HIP_PATH="$ROCM_PATH"
export PATH="$ROCM_PATH/lib/llvm/bin:$ROCM_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$ROCM_PATH/lib:$ROCM_PATH/lib/llvm/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
JOBS=4 bash "$KIT/build.sh" 2>&1 | tee build.log
```

[build.sh](build.sh) は build-gfx1151 を新規に作成します。[行列演算試験](check.hip) は INT8 を3種類×4,096件で完全一致、FP16 と BF16 は整数値の入力で各256件を絶対誤差0.0002未満で判定します。その後、CLI と6本の試験をビルドし、INT8 行列積、畳み込み、VAE、Flash Attention、Attention のオーバーフローを検査します。スキップ表示も確認してください。測定時には Flash Attention の任意の参照データがなく、試験は開発の各段階で順次実行しました。公開スクリプトでは最終パッチに対して一括実行します。

## 4. 手元の利用許諾済みモデルで生成する

同じシェルと engine ディレクトリで続行します。MODELS は読み取り専用のモデルルートに合わせます。[5ファイルのハッシュ](../weights.sha256) と配置を確認してください。

```text
diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors
text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors
loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors
vae/minimax_h3_video_vae_int8_convrot.safetensors
vae/minimax_h3_audio_vae_fp32.safetensors
```

```bash
MODELS=/models
RUN=$(mktemp -d "$PWD/h3-run.XXXXXXXX")
echo "$RUN"
build-gfx1151/tela doctor --models "$MODELS" --json
python3 "$KIT/replay.py" "$MODELS" "$RUN/first" --cache "$RUN/cache" --dry-run
python3 "$KIT/replay.py" "$MODELS" "$RUN/first" --cache "$RUN/cache"
python3 "$KIT/replay.py" "$MODELS" "$RUN/reuse" --cache "$RUN/cache"
python3 "$KIT/replay.py" "$MODELS" "$RUN/auto" --cache "$RUN/cache" --graph-auto
```

[replay.py](replay.py) は各測定前に重み5点を照合します。この読み込みで OS キャッシュが温まることがあります。dry-run は引数の表示だけです。初回は変換済み重みを新規作成し、2回目は再利用します。任意の3回目はグラフ実行の選択をエンジンに任せます。プロンプトキャッシュは全回無効です。run.log の packed と cache_hit、グラフ設定を確認してください。sm_86 は HIP 版の機能選択用の表示です。生成プロセスの上限は600秒です。温度は別途監視し、一時領域の解放前に出力一式を保存してください。

成功時は command.json、run.log、video.mp4、result.json が残ります。計測範囲は起動からプロセス終了までです。864×480、56フレーム、24 fps、ステレオ AAC 32 kHz を検査します。音声のハッシュはデコーダーの末尾パディングを除くため各チャンネル74,400サンプルまでを使います。[英語版の参照ハッシュ](README.md#4-render-with-your-own-authorized-weights) と[実測値](../results.csv)を参照してください。環境やコーデックにより出力は変わり得ます。

## 確認できた範囲

公開パッチで測定時の8ファイルをバイト単位で再現し、シェルの構文、Git ツリー、グラフ設定2通りの生成引数を確認しました。引数の比較ではファイルの場所だけを除外しました。GPU の時間は元の実験での測定値です。今回まとめたスクリプト一式を別の GPU 環境で最初から最後まで再実行する確認は行っていません。
