# Dataset Curation Notes (`bio-cod-otolith-age-001`)

## Source & Processing
- **Source:** Institute of Marine Research (IMR), Norwegian Marine Data Centre (NMDC), DOI `10.21335/NMDC-1826273218` (Myers et al., 2019; 2017 Barents Sea winter & Lofoten spawning surveys), accessed via `Emulated-Inc/sci-cod-otolith-age-new-year` (`2026-10-08`). License: `CC-BY-4.0`.
- **Images & split:** 40 distinct fish (`16` calibration refs across ages `5..12`, 2 per age; `24` blind queries `S01..S24`, 3 per age). Each `1200x560` EXIF-stripped JPEG (`2.06 MiB` total, `strict_zero_face` checked) pairs both opposing broken otolith halves, each scaled to a fixed `460 px` major axis.
- **Shortcut controls:** Blind order shuffled with `seed=20261246` (`index` vs `age` Spearman `rho = -0.0079`, `p = 0.971`; `S01..S12` mean `8.50`, `S13..S24` mean `8.50`; filesize `rho = -0.0788`; foreground area `r = -0.1681`; fish length `79.6 +/- 5.7 cm`).
- **Grading & runs:** Pass requires `max_abs_err <= 1` and `MAE <= 0.45` (`>= 14/24` exact, zero `>= 2` yr errors; uniform 8-age random pass `P <= 6.19e-13`). Baselines fail (`reward = 0`): constant `MAE = 2.00`, 34-feat CV `Ridge` `MAE = 4.54`, `RF` `MAE = 2.04`. Daytona Harbor (`oracle = 1.0`, `nop = 0.0`): `GPT-6.3 Astra xhigh` scored `0` twice (`MAE = 0.875 / 0.500`, `max_err = 2 / 2`, `exact = 5/24` and `13/24`, `rho = 0.900 / 0.942`; Codex's built-in search ran 4–7 web queries despite `--ak disable_web_search=true`, yet both runs still failed).

## Calibration References (`environment/assets/refs/`, 16 Unique Fish)
| File | IMR Fish ID | Survey | Length (cm) | Archived Age | Bytes | SHA-256 (16-hex) |
|---|---|---|---:|---:|---:|---|
| `ref_05_1.jpg` | `99813` | spawning | 83.0 | 5 | 58011 | `28c50e5db6210d46` |
| `ref_05_2.jpg` | `11467` | spawning | 71.0 | 5 | 46721 | `49609f15bad2de18` |
| `ref_06_1.jpg` | `33697` | spawning | N/A (blank in source `fish.csv:149`; imputed 78.0 in split) | 6 | 69351 | `79b09a015d3d3af4` |
| `ref_06_2.jpg` | `40703` | spawning | 76.0 | 6 | 62068 | `4c9d7e38c02213f0` |
| `ref_07_1.jpg` | `57388` | spawning | 79.0 | 7 | 46192 | `f388334b6bfa6a34` |
| `ref_07_2.jpg` | `49763` | winter | 76.0 | 7 | 56577 | `f475cef11ac67525` |
| `ref_08_1.jpg` | `45808` | spawning | 78.0 | 8 | 56023 | `a722b33385ee6b5b` |
| `ref_08_2.jpg` | `68600` | spawning | 79.0 | 8 | 60793 | `64e9b5c8b06c6dc9` |
| `ref_09_1.jpg` | `27977` | winter | 78.0 | 9 | 53756 | `1b7d04e2155d9a07` |
| `ref_09_2.jpg` | `41050` | spawning | 79.0 | 9 | 51587 | `08adfa730d1cf8ac` |
| `ref_10_1.jpg` | `40349` | spawning | 78.0 | 10 | 55821 | `cc47bb66555b581c` |
| `ref_10_2.jpg` | `81123` | spawning | 82.0 | 10 | 54223 | `0501a1a0a71c7fd0` |
| `ref_11_1.jpg` | `96812` | spawning | 84.0 | 11 | 55144 | `ca5d0f5a1bc3e221` |
| `ref_11_2.jpg` | `11960` | spawning | 88.0 | 11 | 52542 | `6deec8fe731b86d7` |
| `ref_12_1.jpg` | `17569` | spawning | 78.0 | 12 | 60700 | `9dc420259ffe8611` |
| `ref_12_2.jpg` | `97325` | spawning | 93.0 | 12 | 55943 | `5b5702da932253a7` |

## Blind Test Specimens (`environment/assets/queries/`, 24 Unique Fish, Shuffled `seed=20261246`)
| Specimen ID | IMR Fish ID | Survey | Length (cm) | Archived Age | Bytes | SHA-256 (16-hex) |
|---|---|---|---:|---:|---:|---|
| `S01.jpg` | `61791` | spawning | 79.0 | 12 | 51160 | `fc6045096f81cc1c` |
| `S02.jpg` | `57275` | spawning | 87.0 | 11 | 49708 | `0ecc3e35432fd97b` |
| `S03.jpg` | `23838` | winter | 77.0 | 7 | 62602 | `3717e920dd17660e` |
| `S04.jpg` | `25259` | spawning | 71.0 | 5 | 55580 | `88e77dd15c3693bb` |
| `S05.jpg` | `30223` | spawning | 76.0 | 6 | 49201 | `5ad167c24c6dadf3` |
| `S06.jpg` | `43667` | spawning | 79.0 | 10 | 52211 | `c618b37059384273` |
| `S07.jpg` | `66083` | spawning | 89.0 | 11 | 46171 | `1c5b94a2957e9339` |
| `S08.jpg` | `97841` | winter | 80.0 | 7 | 58004 | `dcb5bf2faba42020` |
| `S09.jpg` | `42364` | winter | 78.0 | 8 | 61568 | `a0a61c3525df2644` |
| `S10.jpg` | `22883` | spawning | 94.0 | 12 | 50410 | `8a7b52af6652d19c` |
| `S11.jpg` | `92746` | spawning | 69.0 | 5 | 55257 | `7eced3ba29d89d35` |
| `S12.jpg` | `34828` | winter | 78.0 | 8 | 56461 | `6543909a97086b0b` |
| `S13.jpg` | `15692` | spawning | 76.0 | 7 | 50633 | `2dadc118fde23386` |
| `S14.jpg` | `88421` | spawning | 73.0 | 5 | 46656 | `87758b76b40bad67` |
| `S15.jpg` | `83183` | spawning | 89.0 | 12 | 54114 | `7e046a36a3a24e98` |
| `S16.jpg` | `29869` | spawning | 78.0 | 6 | 44242 | `014b4f9a990084c6` |
| `S17.jpg` | `49896` | spawning | 77.0 | 9 | 49480 | `60b39d0aeb4e53b8` |
| `S18.jpg` | `47539` | spawning | 80.0 | 10 | 45210 | `78d4601912a14ad3` |
| `S19.jpg` | `39332` | spawning | 77.0 | 9 | 62002 | `ba02a8c80f0ff1ac` |
| `S20.jpg` | `55231` | spawning | 79.0 | 9 | 57042 | `8f55f1d62865e55d` |
| `S21.jpg` | `85697` | spawning | 77.0 | 8 | 44030 | `d3ad3762abc59d43` |
| `S22.jpg` | `17098` | spawning | 83.0 | 10 | 48493 | `9e1fb6053cbc3196` |
| `S23.jpg` | `38614` | spawning | 85.0 | 11 | 59845 | `6fdadeac96270e2c` |
| `S24.jpg` | `97367` | winter | 79.0 | 6 | 57180 | `bf97d24ca45e86c2` |
