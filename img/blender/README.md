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
| #2 | 2.5 | 02_hard / 02_soft |
| #3 | 2.5 | 03_key / 03_key_fill / 03_key_fill_rim |
| #4 | 2.5 | 04_highkey / 04_lowkey |
| #6 | 3.3 | 06_tele_far（135mm）/ 06_wide_near（24mm）※2026-11-29 木と色を直した版 |
| #13 | 6.4 | 13_diffuse / glossy / emission / sum、13_ao |
| #14 | 6.4 | 14_depth / normal / id |
| #16 | 6.4 | 16_no_catcher / 16_with_catcher |
| #20 | 8G.2 | 20_ngon_cage（紫がNゴン）/ 20_ngon_shaded（縞模様の映り込み） |
| #23 | 8G.3 | 23_rough_metal（上：非金属、下：金属、左→右ラフネス0→1） |
| #28 | 8G.6 | 28_lens_18mm / 50mm / 135mm |
| #32 | 8G.7 | 32_samples_16（0.7秒）/ 128（2.6秒）/ 1024（18.2秒）/ 16_denoise（2.7秒）、1600×900 |

## 2026-12-04 追加（3DCG編）
- 37_bevel：角が鋭い箱／角を丸めた箱（8G.2）
- 39_smudge_clean / 39_smudge_dirty：つやのむらなし／あり（8G.3）
- 41_nofog / 41_fog：霧なし／あり（8G.6、Outdoorシーン、35mm）
- 49_dof_f1 / f4 / f16（結晶を置いた版。古い画像が残らないよう48から改名）：F値の比較（8G.6。うーぱるぱるのファイル D:\blender　ファイル\claude_Blender\timelapse_MV.blend、シーン01_Intro、フレーム13、35mm。42_f*は差し替えで削除）
- 45_eevee / 45_cycles：EEVEEとCycles（8G.7、標準シーン）
- 44_standard / 44_agx：ビュー変換の比較（8G.7）
- 47_comp_step1〜4：素のレンダー→色を整える→ストリーク→ブルーム（8G.8。うーぱるぱるのファイル D:\blender　ファイル\backroom1.blend のコンポジットを途中で切って書き出した。4が完成形。46_step1〜4は差し替えで削除）
- 元データは standard_scene.blend のシーン Smudge、DOF、Bevel（新規）と Scene、Outdoor。書き出しのPNGは Documents\MovieQuest_Blender\out。
