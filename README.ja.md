# MiniMax H3の生成速度を検証　AMD Ryzen AI・DGX Spark・RTX 4060 Ti・RTX 3060

> **nabe2030による独立した検証です。** Sfumato AIとの提携・公認関係はありません。エンジン本体と公式リリースは [sfumato-ai/tela](https://github.com/sfumato-ai/tela) をご覧ください。

[English](README.md) · [DGX Sparkの詳細](experiments/spark/README.md) · [RTX 4060 Tiの再現手順](experiments/4060ti/README.md) · [測定データ](experiments/4060ti/results.jsonl) · [次の検証計画](PLAN.md)

**2027年1月2日 · [RTX 3060を2枚使って1344×768の動画を同時生成](experiments/3060/README.ja.md#v064-dual)**　tela v0.6.4で2本を生成する時間は、1枚で219.28秒、2枚で113.98秒。処理能力は1.92倍で、両seedともデコード後の映像と音声が一致しました。[グラフ](experiments/3060/v064-dual.png) · [CSV](experiments/3060/v064-dual.csv)

**2026年12月29日 · [tela-rocm PR #11 がマージ。Radeon 8060S で MiniMax H3 の生成が9.93倍に](experiments/ryzen-ai/pr11/README.ja.md)**　キャッシュ利用時の中央値は1,000.33秒から100.74秒へ。全10本のMP4が音声込みで完全一致しました。

## DGX Spark で検証した tela v0.6.3 の変更点

tela v0.6.3 では画像の生成途中にプレビューを確認でき、LoRA を適用するノイズ量の範囲とブロックを指定できます。 DGX Spark で MiniMax H3 の動画を生成すると、13本すべてが v0.6.2 と音声込みでバイト単位で一致しました。横長107フレーム9本の生成時間の中央値は 47.454 秒から 47.492 秒になりました。差は38ミリ秒で、完了確認の間隔（250ミリ秒）を下回りました。

[**ComfyUI と月の妖精のダンスを見比べる · 007**](https://framevote.nabe2030.workers.dev/?round=007&lang=ja) · [前版と新版を確認する · 008](https://framevote.nabe2030.workers.dev/?round=008&lang=ja) · [テスト内容と実測値](experiments/spark/v0.6.3/README.ja.md)

[![Framevote 007 · Moon Fairy](experiments/spark/v0.6.3/moon-007.jpg)](https://framevote.nabe2030.workers.dev/?round=007&lang=ja)

## 機種から探す

**2026年12月28日 · [RTX 3060の追試](experiments/3060/vram/README.ja.md#dit再読み込み)**　公式版で測った2回目以降の生成時間の差は14.495秒。別の診断版で、次のリクエスト時にDiTを再読み込みする時間は中央値14.509秒でした。[本家への報告](https://github.com/sfumato-ai/tela/issues/574#issuecomment-8138023563)

| 検証リポジトリ | 構成 | 主な検証内容 |
|---|---|---|
| [DGX Spark](https://github.com/nabe2030/tela-dgx-spark/blob/main/README.ja.md) | NVIDIA GB10 | 動画1本の生成時間、ComfyUI との比較、バージョン間の出力一致 |
| [EVO-X2](https://github.com/nabe2030/tela-evo-x2/blob/main/README.ja.md) | Ryzen AI Max+ 395・Radeon 8060S | Linux での HIP・Vulkan、D128 Attention の高速化 |
| [RTX 2枚構成](https://github.com/nabe2030/tela-multi-rtx/blob/main/README.ja.md) | RTX 4060 Ti 16 GB ×2 ／ RTX 3060 12 GB ×2 | 動画2本の同時生成、1枚での VRAM 上限とキャッシュ |

各リポジトリから測定条件と元データをたどれます。機種間で比べる際は、起動済みサーバーでの1本、プロセス起動を含む1本、2本が両方完成するまでの時間を区別してください。

**開発用フォーク**　[tela-vulkan](https://github.com/nabe2030/tela-vulkan) は ajwahab 氏の Vulkan ブランチに変更を提案するためのフォークです。[D128 シェーダーの PR](https://github.com/ajwahab/tela/pull/1) · [旧パッチの実測](experiments/ryzen-ai/optimization/README.ja.md)

**動画で見比べる**　[DGX Spark で ComfyUI と tela を比較](https://framevote.nabe2030.workers.dev/?round=004&lang=ja) · [RTX 3060 と DGX Spark の13組](https://framevote.nabe2030.workers.dev/?round=006&lang=ja)

<details>
<summary>これまでの検証記事と測定結果を開く</summary>

## RTX 3060 12 GBを2枚使い、864×480の動画2本を64.77秒で生成

[各GPUで別の動画を作る試験](experiments/3060/README.ja.md)では、逐次119.636秒、同時64.772秒で、処理量は1.85倍でした。再測定では逐次134.784秒、同時76.760秒でした。[1枚でのサーバー試験](experiments/3060/vram/README.ja.md)ではVRAM予算を10 GiBにすると2回目以降の中央値が59.682秒から45.175秒になり、同じプロンプトのキャッシュも使うと42.572秒になりました。

[Framevote 006でRTX 3060とDGX Sparkの13組を見比べる](https://framevote.nabe2030.workers.dev/?round=006&lang=ja)。別途生成した標準設定の動画で、テキストエンコーダーの精度も異なります。

## Radeon 8060S で HIP は99.47秒、Vulkan は186.22秒

音声付き56フレームを3つのseedで測定しました。単発の平均生成時間はHIPで3.83%、Vulkanで20.39%短縮し、各方式で改良前後のMP4が一致しました。HIPは変換済み重みを再利用しています。

[実測と高速化の仕組み](experiments/ryzen-ai/optimization/README.ja.md) · [パッチと手順](experiments/ryzen-ai/optimization/BUILD.md) · [CSV](experiments/ryzen-ai/optimization/runs.csv)

## AMD Ryzen AI Max+ 395 · tela-rocm v0.6.1 でも映像と音声が一致

Linux の Radeon 8060S で、独自に移植した **v0.6.1-rocm.1 は初回110.68秒、重みのキャッシュ利用時は110.38秒と103.13秒**でした。旧版の初回は108.12秒、同じマシンで過去に測定した ComfyUI ROCm は215.51秒です。起動から音声付き56フレームの保存までを測りました。

[高速化の仕組みと検証結果](experiments/ryzen-ai/README.ja.md) · [測定値](experiments/ryzen-ai/results.csv)

## 白い月の妖精のダンス · DGX Sparkでtela v0.6.1を検証

[**ブラインド比較を開く · Framevote 004 ↗**](https://framevote.nabe2030.workers.dev/?round=004) · [測定条件と結果（英語）](experiments/spark/v0.6.1/README.md)

[![Moon Fairy · Round 004](experiments/spark/v0.6.1/moon-004.jpg)](https://framevote.nabe2030.workers.dev/?round=004)

[v0.6.1の変更点と検証結果](experiments/spark/v0.6.1/README.md#what-changed-from-v060)　H3の画像アップスケールと映像より長い音声の処理を修正し、トークナイザーを並列化。統合メモリを含むGPUメモリの計算方法も変わりました。DGX Sparkで再生成した横動画12本は、すべてv0.6.0のMP4とバイト単位で一致しました。画像拡大と長い音声の修正はこのテストの対象外です。

ダンスは別の比較です。2本を同時に再生し、音声を切り替えて比較できます。投票せずにエンジン名を見ることもできます。起動完了後の初回生成はComfyUIが113.767秒、telaが48.239秒でした。各1本の実測です。

## DGX Sparkでの動画1本の生成時間　2026年12月25日

同じGB10でMiniMax H3のモデルとプロンプトをそろえ、5つのシードで比較しました。起動後の初回を除くと、**生成時間の中央値はComfyUIの47.895秒に対してtelaは22.133秒。53.8%短縮**しました。5組すべてでtelaが先に処理を終えました。

| リクエストからファイル完成の確認まで | ComfyUI 0.46.0 | tela 0.5.26 |
|---|---:|---:|
| 常駐時の中央値（各5回） | 47.895秒 | 22.133秒 |
| 起動完了後の初回の中央値（各2回） | 52.055秒 | 22.358秒 |

テキスト入力のみ、Turbo 8ステップ、864×480、56フレーム、24 fps、ステレオ音声付きの約2.33秒の動画です。14本すべてで映像と音声をデコードできました。一部で音量差があり、画質・音質や同期は未評価です。長尺や参照画像付きの生成は今後検証します。

[計測条件・プロンプト・制約](experiments/spark/README.md) · [全14件の測定値](experiments/spark/results.csv)

## telaとは

[Sfumato AIのtela](https://github.com/sfumato-ai/tela/tree/v0.5.26) はC++20とCUDAで書かれた推論エンジンです。今回使った動画生成モデルは [MiniMax H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) です。重みを用意すると、`tela render` コマンドで文章からステレオ音声付きの動画を生成できます。[ローカルHTTPサーバー](https://github.com/sfumato-ai/tela/blob/v0.5.26/docs/cli.md)として動かしたり、[ComfyUIから呼び出したり](https://github.com/sfumato-ai/tela/tree/v0.5.26/comfyui)することもできます。

注目したのは、GPUのメモリに収まりきらない重みの扱いです。初回のログでは、**全50ブロックのうち38ブロックがGPUに常駐**し、残り12ブロックは必要に応じて転送されていました。16GBのカード1枚でH3が動くなら、2枚に別々の動画を任せるとどれだけ時間を短縮できるのか。これが今回の検証テーマです。

## 速報　動画2本の生成が65.96秒から37.59秒に（2026年12月25日）

**RTX 4060 Ti 16GBを2枚使うと、独立した動画2本の完成時間が65.96秒から37.59秒に短縮されました。** 2本あたりの所要時間は43%減り、処理本数は同じ時間で換算すると1.75倍です。各GPUに1本ずつ割り当てました。動画1本を2枚に分けて処理する試験は未実施です。

![2本の生成にかかった時間。順次65.96秒、同時37.59秒](experiments/4060ti/timing.svg)

| 生成方法 | 中央値 | 5試行の範囲 |
|---|---:|---:|
| GPU 0で1本 | 33.015秒 | 32.897〜33.155秒 |
| GPU 1で1本 | 32.933秒 | 32.921〜33.024秒 |
| 2本を順番に生成した合計 | 65.961秒 | 65.818〜66.088秒 |
| 2本を同時に生成し両方が完了するまで | 37.586秒 | 37.134〜37.931秒 |

計20本すべてを復号できました。同じGPU・同じSeedで順次生成と同時生成を比べた10組すべてで、復号後の映像とステレオ音声のハッシュが一致しました。tela内の再現性を確認した結果です。画質の評価とComfyUIとの比較はこれからです。

### 同時生成でどこが遅くなったか

| 1本あたりの処理時間（各10本の中央値） | 順次生成 | 同時生成 |
|---|---:|---:|
| エンコード | 2.44秒 | 4.90秒 |
| DiTサンプリング | 21.25秒 | 21.45秒 |
| VAEデコード | 2.52秒 | 2.57秒 |

同時実行でエンコード時間は約2倍になり、DiTの処理時間の増加は約1%にとどまりました。原因はまだ特定できていません。表の各工程には起動や出力処理の一部が含まれません。

LinuxのKubernetes GPU Pod内でtela v0.5.26 cu128を使用しました。FL2VA INT8 ConvRot、Turbo 8ステップ、864×480、24fps・56フレーム、ステレオ音声付きです。[本家Issue #146への報告](https://github.com/sfumato-ai/tela/issues/146#issuecomment-8063760217)

## 今後の比較

1.75倍はRTX 4060 Ti 2枚でtelaの処理量を比べた値です。DGX SparkではGPU 1基で動画1本の生成時間を比べました。次は長尺や参照入力で品質と機能を検証します。

AMD EVO-X2 では[独自移植した HIP 版と Vulkan 版](experiments/ryzen-ai/README.ja.md)を検証しました。公式 CUDA 版とは別の実装です。

エンジンとモデルの重みは別途入手してください。利用条件は [telaのライセンス](https://github.com/sfumato-ai/tela/blob/v0.5.26/LICENSE) と [MiniMax H3のモデルカード](https://huggingface.co/MiniMaxAI/MiniMax-H3) で確認できます。

</details>
