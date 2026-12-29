# Dataset Curation Notes (`bio-nematode-cyst-001`)

## Source & Processing
- **Source:** PheNeSens beet cyst nematode (*Heterodera schachtii*) filter-paper archive, Chen et al. (2022), *Frontiers in Plant Science* `13:965254`, Zenodo DOIs `10.5281/zenodo.6806398`, `6861775`, and `6870064`, accessed via `Emulated-Inc/sci-nematode-cyst-count-soil`. License: `CC-BY-4.0`.
- **Images & split:** 24 full-resolution micrographs (`2056x1504` RGB JPEGs, `~17 um/px`, `15.49 MiB` including 4 PNG masks, EXIF stripped, `strict_zero_face` checked): `4` labeled reference plates (`113` cysts) and `20` blind plates (`P01..P20`, `519` cysts across `6..55` per plate). SIFT + RANSAC checks confirm zero reference-to-blind overlap (`max_inliers <= 9` across all 80 pairs); three blind pairs (`P01-P14`, `P01-P17`, `P04-P14`) share partial ~15–26% adjacent framing overlap.
- **Ground truth & grading:** Centroids come directly from PheNeSens human-outlined instance masks (verified within `0.07 px`). Clustered cysts keep separate centroids (`ref_04` has `52` cysts across `44` connected components). Pass gate: 1-to-1 Hungarian match within `30.0 px` (`+ 1e-9` float tolerance), `pooled_f1 >= 0.84`, `count_mae <= 2.3`, and `>= 17/20` plates with `F1 >= 0.72` (max `500` centroids/plate).
- **Baselines & Daytona runs:** Empty/random `F1 = 0.000`; 16-feature blob RF trained on references `F1 = 0.0492`, `MAE = 19.45` (`reward = 0`). Daytona Harbor (`oracle = 1.0`, `nop = 0.0`): `GPT-6.3 Astra xhigh` scored `0` twice (`F1 = 0.7897 / 0.8096`, `MAE = 3.00 / 2.45`, `15/20` and `16/20` passed; Run 2 installed PyTorch and loaded DINOv2 weights yet still failed all three gates).

## Reference Plates (`environment/assets/references/`, 4 Plates, 113 Cysts)
| Ref ID | Source Plate ID | Cysts | Dark Debris Frac | Bytes | SHA-256 (16-hex) |
|---|---|---:|---:|---:|---|
| `ref_01.jpg` | `116` | 12 | 0.445 | 773964 | `e8e3e6e7c1563ac0` |
| `ref_02.jpg` | `056` | 17 | 0.258 | 716042 | `f416c8fa44461b29` |
| `ref_03.jpg` | `194` | 32 | 0.255 | 556276 | `79d5475a8b3a9f1e` |
| `ref_04.jpg` | `168` | 52 | 0.356 | 573688 | `ded856d88bf856a1` |

## Blind Evaluation Plates (`environment/assets/plates/`, 20 Plates, 519 Cysts)
| Plate ID | Source Plate ID | Cysts | Dark Debris Frac | Bytes | SHA-256 (16-hex) |
|---|---|---:|---:|---:|---|
| `P01.jpg` | `066` | 16 | 0.303 | 690228 | `c030d85e9d4c9d35` |
| `P02.jpg` | `047` | 55 | 0.435 | 646246 | `971ec8cdc9177f5d` |
| `P03.jpg` | `147` | 36 | 0.258 | 522860 | `304376f47fd074c8` |
| `P04.jpg` | `068` | 23 | 0.432 | 654165 | `5e5446cee5192684` |
| `P05.jpg` | `182` | 16 | 0.252 | 797464 | `89a3b8884096e376` |
| `P06.jpg` | `019` | 6 | 0.618 | 711692 | `9dc9563f01279bb9` |
| `P07.jpg` | `007` | 8 | 0.359 | 701139 | `aa0952e7933cc1fa` |
| `P08.jpg` | `153` | 52 | 0.315 | 708728 | `6f27f136fee048ab` |
| `P09.jpg` | `009` | 22 | 0.325 | 677317 | `f1c6e67e85db0855` |
| `P10.jpg` | `229` | 14 | 0.262 | 732933 | `e604bfb6b611129f` |
| `P11.jpg` | `204` | 24 | 0.373 | 603821 | `ea41e529aace9273` |
| `P12.jpg` | `103` | 40 | 0.266 | 607711 | `3ea9c0a4f355e1f4` |
| `P13.jpg` | `013` | 17 | 0.348 | 654556 | `eb1cd701c0c4b005` |
| `P14.jpg` | `067` | 18 | 0.283 | 638812 | `7a94b2b60aa2543e` |
| `P15.jpg` | `010` | 22 | 0.629 | 742724 | `90ab9067f7c019ad` |
| `P16.jpg` | `196` | 39 | 0.258 | 537145 | `4e06d89145a57186` |
| `P17.jpg` | `073` | 13 | 0.346 | 702038 | `e89aff14cc120496` |
| `P18.jpg` | `133` | 40 | 0.397 | 780875 | `4e0cfd16f81adcc9` |
| `P19.jpg` | `220` | 29 | 0.613 | 817881 | `e2d71d4dc13625ff` |
| `P20.jpg` | `015` | 29 | 0.437 | 665626 | `bf4589f10c922060` |
