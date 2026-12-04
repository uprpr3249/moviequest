# Blenderで作った図（優先度A、2026-11-29）

サイトでの置き場所：リポジトリの img/blender/（プロジェクトファイルも同じ img/blender/）。
候補リスト：リサーチ/Blender図_候補.md　一覧の確認用：プレビュー/Blender図_優先度A.png

- 元の .blend とPNGは、うーぱるぱるのPCの Documents\MovieQuest_Blender にある（standard_scene.blend にシーン Scene / Outdoor / Catcher / Ngon / Materials）。
- Blender 5.3、Cycles（OptiX、RTX 5070）。表示変換はAgX。#13・#14のパスはEXRから自前で合成（Standard相当のsRGB変換、足すと完成画に戻ることを確認済み）。

## 使った素材（どちらもCC0、クレジット表記の義務なし）
- 胸像：Poly Haven「Marble Bust 01」（Rico Cilliers）。白い石膏風の材質に差し替えて使用。
- 木：Poly Haven「Jacaranda Tree」（#6・#28の比較対象）。
- HDRI：Poly Haven「Abandoned Parking」（#16の背景と光）、「Studio Small 09」（#23の光）。

## ファイルと候補番号
| 番号 | 章 | ファイル |
|---|---|---|
| #1 | 1.3 | 01_light_front / side / back |
| #2 | 2.5 | 02b_hard / 02_soft（02bは2026-12-05撮り直し） |
| #3 | 2.5 | 03b_key / 03b_key_fill / 03b_key_fill_rim（2026-12-05撮り直し） |
| #4 | 2.5 | 04_highkey / 04_lowkey |
| #6 | 3.3 | 06_tele_far（135mm）/ 06_wide_near（24mm）※2026-11-29 木と色を直した版 |
| #13 | 6.4 | 13b_diffuse / glossy / emission / sum、13b_ao（2026-12-05撮り直し） |
| #14 | 6.4 | 14b_depth / normal / id（2026-12-05撮り直し） |
| #16 | 6.4 | 16_no_catcher / 16_with_catcher |
| #20 | 8G.2 | 20_ngon_cage（紫がNゴン）/ 20_ngon_shaded（縞模様の映り込み） |
| #23 | 8G.3 | 23_rough_metal（上：非金属、下：金属、左→右ラフネス0→1） |
| #28 | 8G.6 | 28_lens_18mm / 50mm / 135mm |
| #32 | 8G.7 | 32_samples_16（0.7秒）/ 128（2.6秒）/ 1024（18.2秒）/ 16_denoise（2.7秒）、1600×900 |

## 2026-12-04 追加（3DCG編）
- 37_bevel：角が鋭い箱／角を丸めた箱（8G.2）
- 39_smudge_clean / 39_smudge_dirty：つやのむらなし／あり（8G.3）
- 41_nofog / 41_fog：霧なし／あり（8G.6、Outdoorシーン、35mm）
- 51_dof_f0_1 / f1：F値の比較（8G.6。2026-12-05に50_dof_*から撮り直し。うーぱるぱるのファイル timelapse_MV.blend、シーン03_Chorus、フレーム1066、18mm。48・49_dof_f*と50_dof_f16は削除）
- 45_eevee / 45_cycles：EEVEEとCycles（8G.7、標準シーン）
- 44_standard / 44_agx：ビュー変換の比較（8G.7）
- 47b_comp_step1〜4（2026-12-05に47_comp_*から撮り直し）：素のレンダー→色を整える→ストリーク→ブルーム（8G.8。うーぱるぱるのファイル D:\blender　ファイル\backroom1.blend のコンポジットを途中で切って書き出した。4が完成形。46_step1〜4は差し替えで削除）
- 元データは standard_scene.blend のシーン Smudge、DOF、Bevel（新規）と Scene、Outdoor。書き出しのPNGは Documents\MovieQuest_Blender\out。

## 2026-12-05 撮り直し（古い画像がブラウザに残らないよう別名で書き出し、旧ファイルは削除）
.blend はどれも上書き保存していない。変更は撮影用に一時的に入れただけ（バックグラウンドのBlenderで開いて設定を変え、そのまま書き出して閉じた）。書き出しのPNGと合成前のEXRは Documents\MovieQuest_Blender\out\refix_20261205。WebPはffmpeg（libwebp）で、横長はquality 85、縦長（02b・03b）は92。
- 13b_* / 14b_*（6.4）：standard_scene.blend のシーン Scene。立方体（Box）の6面が Shade Smooth だったので Shade Flat にした。法線パスで面ごとに色がそろい、AOの立方体の下に出ていたアーチ状の影も消えた。ほかは同じ手順（Cycles 256サンプル、1600×900、マルチレイヤーEXRから自前で合成：拡散＝(直接＋間接)×色、光沢も同様、AOと発光はsRGB変換、法線は×0.5＋0.5をそのまま、深度は旧図と同じ一次式 1.3705−0.3436×距離、IDは物体インデックスに旧図と同じ色を割り当て）。
- 03b_*（2.5）：シーン Scene、カメラ Camera（レンズ71mm、X回転84.4°、720×900、128サンプル）。PassProps（立方体・球・リング）は非表示。背景板の色を0.05に下げてワールドを0にし、キー（左前、エリア0.4m・32W）、フィル（右前、エリア1m・5W）は3枚共通。リムは胸像の後ろ左右に2灯（エリア0.3m、右350W・左250W）を置き、ライトリンクで胸像（Collection）だけを照らすようにした（背景板や床に光が回らないので、肩と頭の輪郭だけが明るくなる）。
- 02b_hard（2.5）：同じカメラで、左前の点光源（半径0.01m、400W）＋ワールド0.15。02_softは旧版のまま。
- 胸像の Shadow Terminator：Geometry Offset はもともと0.1（既定値）だった。髪の影のギザつきはこれでは消えず、Shading Offset を0.15にしたら消えたので、02b・03bはどれもGeometry 0.1＋Shading 0.15。
- 47b_comp_step1〜4（8G.8）：backroom1.blend のコンポジット、フレーム79、1200×675、256サンプル。ストリークのGlareを Threshold 1.0→0.5、Fade 0.90→0.93、Strength 0.026→0.5 に変えた。ほかのノード（色のグループ、ブルーム）は元のまま。step1＝Render Layers、2＝グループの後、3＝ストリークの後、4＝ブルームの後（完成形）。
- 51_dof_f0_1 / f1（8G.6）：timelapse_MV.blend、シーン 03_Chorus、フレーム1066、18mm、1200×675、64サンプル。右上の白い前景物はカメラ直前（約0.7m）にある2本目の手（tripo_node_…4d70.001）で、カメラを少し振っても画面上部に残ったため、撮影時だけレンダー非表示にした。光る玉（M_Core_Warm）の発光を40→5に下げ、ピントはC_Focus（玉の中心、3.66m）から玉の輪郭の距離3.5mに変えた。F0.1は玉だけ、F1は奥の手もくっきりする。
