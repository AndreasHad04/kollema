# Where these labels come from

Every label was computed from the public scans. The model behind all of them is winding surface model v3 of the Vesuvius Challenge (scrollprize, Hugging Face). In five of the seven flat blocks a small net of ours had votes too, and that net learned from surfaces that Forrest published. No sheet was traced by hand.

## The chain

1. **Scan.** The volumes in the table below, read from the public bucket.
2. **Winding surface model v3** reads them in crops of 192 voxels, one crop every 96. In a crop its phase says how many sheets lie between two places.
3. **The count.** All crops of a block vote, one cut through the whole graph gives every place its number. This is our own program. It has no training data. Which way the numbers rise is set before the count. In PHercParis4 they rise outward from the centre line that the team of the Vesuvius Challenge published for this scan. The seven flat blocks and the 32 papyri counted in blocks have no centre line. In a flat block the numbers rise from one face of the stack to the other, the direction comes from the shape of the papyrus in the scan. In a block of the 32 papyri it comes from the way the sheets face in the scan and points away from the middle of the scan.
4. **Surfaces** are drawn where the number is whole. Where one steps from one sheet to the next it is cut, pieces that go on at the same height are put together, and the sheets of a crop are numbered in their order.
5. **Doubt.** The papyrus between two neighbours is weighed in the scan (code 3), surface without fibres is taken for the sample holder (code 5). In the flat blocks v3 is asked once more along every sheet, and where it sees a change to the next sheet, 24 voxels on both sides get code 4. In PHercParis4 code 4 stands where the count contradicts itself or the surface leaves its layer in the scan. These are rules, none of them was trained.
In version 1.2 a check that does not know the winding model marks more places with code 4, by the heights of the sheets and by the layers in the scan, see the [README](README.md#the-check). It took nothing from anybody else's surfaces.
6. **Two counts.** Every block of the 32 papyri was counted twice. The labels come from the second count. A crop stays only when the first count gives it the same label on 99 of 100 places, 341 of 12,132 crops did not. `blocks.csv` says for every block how far its counts agree.
7. **A crop stays** when at least three spaces between neighbouring sheets are sure and 35 of 100 of its volume lie in such spaces.

## What is left of other people's work

| where | what | what it is not |
|---|---|---|
| the 32 papyri counted in blocks, all of them also in ATLAS-30K (Qual) | the places. The blocks lie where ATLAS-30K has the most patches | no surface, number or direction of ATLAS-30K is in a label. The way the sheets of a block face is taken from the scan. An earlier count of the same blocks took it from ATLAS-30K, and that count has one say left: a crop on which its label is another one is not in the set |
| PHerc1756p, PHerc1585p, cass94snumero, PHerc0525, PHerc1592p | votes. A small net of ours says for a pair of points across a hole whether they lie on one sheet or on two. It learned from the surfaces that Forrest published for the first three | it never voted in a block it had learned from. PHerc0608p and PHerc1482p have no such votes |
| PHercParis4 | the centre line, 146 points from the open data bucket (PHercParis4/representations/umbilicus/20260411134726-umbilicus-20260524235033.json). It says which side of a sheet is outward, and on which half plane a turn gets the next number. The file calls itself an annotation and does not say how the points were set | no sheet and no distance between two sheets comes from it |
| all parts | the measuring. How often surfaces of others and these labels disagree was counted with ATLAS-30K, with the surfaces of Forrest and Qual and with the published wraps. A few settings were picked by such counts: the prices of the count in the flat blocks (each on other blocks), for PHercParis4 about ten settings of the count and the limits of its code 4 on its hand annotations, and in the wide part how many crops of v3 have to agree on a place and how far pieces may lie apart when they are put together | no crop was taken out or changed because a surface of somebody else disagreed |

The next version can pick its blocks by the share of papyrus in the scan. Then nothing of ATLAS-30K is left in the labels.

## Every source and its licence

| in this release | what of others is in it | licence of that | where it is written |
|---|---|---|---|
| labels_*.zip, pairs.csv.gz, crops.csv | computed from the scans and from what winding surface model v3 says about them. No voxel of a scan, no weight of the model, no surface of somebody else | scans CC BY-NC 4.0, model none stated | [LICENSE.txt](https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/LICENSE.txt) of the open data bucket, [page of the model](https://huggingface.co/scrollprize/winding_surface_model_v3) |
| blocks.csv | the places, picked where ATLAS-30K has many patches | MIT | [page of ATLAS-30K](https://huggingface.co/datasets/Qualzz20/ATLAS-30K) |
| volumes.csv, reserved.csv | addresses of the scans, their number of planes, the rule for the reserved third | facts | open data bucket, [prize page](https://scrollprize.org/prizes) |
| exam/PHerc0139.npz, exam/PHerc0172.npz | points on 37 and 44 wraps that the organisers published | CC BY-NC 4.0 | LICENSE.txt of the open data bucket |
| exam/PHerc1756p.npz | node numbers, file names and hashes of surfaces that Qual published. No coordinate | none stated | [README of that upload](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/README.md) |
| windows.py | follows targets() of atlas-mini-h | MIT | [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) |
| small_net.safetensors, small_net.py, train.py | a decoder in the form of atlas-mini-h, trained here with its loss and its augmentation | MIT | [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) |
| exam_reference.json | the result of winding surface model v3 in the exam, numbers only | none stated | [model v3](https://huggingface.co/scrollprize/winding_surface_model_v3) |
| images/hero.jpg, images/check.jpg, images/wall.jpg | scan data with the labels of this set | CC BY-NC 4.0 | as above |
| sheets.py, pairs.py, exam.py, prove_reserved.py | nothing | | |

Read by the programs or used on the way, and not in this release:

| what | for what | licence | where it is written |
|---|---|---|---|
| [backbone of the small net](https://huggingface.co/scrollprize/g256_compassrope_qknorm_step_781000), DINOvol g256 step 781,000 | read from Hugging Face by small_net.py and checked by its hash | none stated | its page has no licence and no README |
| [surfaces of PHerc1756p](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/) by Qual | read from the public address by exam.py and checked by their hashes. They were fitted on the predictions of Qual's own net | none stated | README of that upload |
| surfaces of PHerc1756p, PHerc1585p and cass94snumero by Forrest | the small net that votes in five flat blocks learned from them | none stated | [the uploads](https://dl.ash2txt.org/community-uploads/forrest/) hold no README and no licence |
| ATLAS-30K, surfaces of six flat blocks by Forrest, of cass94snumero by Qual | measuring | MIT, none stated, none stated | as above, [README of cass94snumero](https://dl.ash2txt.org/community-uploads/qual/cass94snumero/sandwich-cass94/README.md) |
| published wraps and hand annotations of PHercParis4 | measuring, and a few settings of that part | CC BY-NC 4.0 | LICENSE.txt of the open data bucket |
| centre line of PHercParis4 | which way its numbers rise, and where a turn gets the next one | CC BY-NC 4.0 | LICENSE.txt of the open data bucket |

## Errors, papyrus by papyrus

The first number is version 1.2, the one in brackets the codes of version 1.1, both counted in the same way on the same places.

| part | measured with | one sheet of theirs, two numbers here, percent of pairs | two sheets of theirs, one number here, percent of pairs | two counts contradict, percent of pairs | crops taken out because the counts differ |
|---|---|---:|---:|---:|---:|
| PHerc0125 | ATLAS-30K | 0.09 of 347,860 (0.37 in 1.1) | 0.06 of 1,298,744 (0.19 in 1.1) | 0.00 of 85,360 | 8 of 439 |
| PHerc0175A | ATLAS-30K | 0.02 of 635,741 (0.04 in 1.1) | 0.00 of 5,264,727 (0.01 in 1.1) | 0.00 of 159,070 | 5 of 823 |
| PHerc0175B | ATLAS-30K | 0.02 of 167,967 (0.05 in 1.1) | 0.00 of 344,579 (0.01 in 1.1) | 0.00 of 35,197 | 0 of 183 |
| PHerc0191 | ATLAS-30K | 0.31 of 121,544 (0.55 in 1.1) | 0.09 of 495,034 (0.43 in 1.1) | 0.01 of 31,690 | 3 of 169 |
| PHerc0211 | ATLAS-30K | 0.33 of 388,327 (0.46 in 1.1) | 0.03 of 8,731,316 (0.10 in 1.1) | 0.04 of 155,417 | 69 of 814 |
| PHerc0257 | ATLAS-30K | 0.36 of 148,794 (0.51 in 1.1) | 0.02 of 393,296 (0.15 in 1.1) | 0.02 of 39,592 | 13 of 207 |
| PHerc0268 | ATLAS-30K | 0.18 of 158,401 (0.22 in 1.1) | 0.00 of 514,409 (0.02 in 1.1) | 0.00 of 29,667 | 1 of 151 |
| PHerc0306B | ATLAS-30K | 0.04 of 418,112 (0.07 in 1.1) | 0.00 of 7,715,748 (0.04 in 1.1) | 0.01 of 169,936 | 52 of 883 |
| PHerc0332 | ATLAS-30K | 0.13 of 136,640 (0.15 in 1.1) | 0.01 of 227,395 (0.11 in 1.1) | 0.00 of 26,554 | 0 of 137 |
| PHerc0343 | ATLAS-30K | 0.30 of 366,039 (0.46 in 1.1) | 0.01 of 1,629,791 (0.04 in 1.1) | 0.00 of 81,598 | 0 of 418 |
| PHerc0358 | ATLAS-30K | 0.18 of 180,077 (0.34 in 1.1) | 0.00 of 124,390 (0.05 in 1.1) | 0.00 of 34,524 | 0 of 180 |
| PHerc0483A | ATLAS-30K | 0.24 of 737,509 (0.28 in 1.1) | 0.00 of 5,500,308 (0.01 in 1.1) | 0.01 of 196,773 | 5 of 1006 |
| PHerc0483B | ATLAS-30K | 0.07 of 196,594 (0.17 in 1.1) | 0.00 of 591,869 (0.01 in 1.1) | 0.00 of 39,174 | 1 of 204 |
| PHerc0490A | ATLAS-30K | 0.11 of 153,417 (0.40 in 1.1) | 0.01 of 385,761 (0.08 in 1.1) | 0.00 of 38,782 | 4 of 202 |
| PHerc0490B | ATLAS-30K | 0.00 of 23,021 (0.00 in 1.1) | 0.00 of 6,272 (0.00 in 1.1) | 0.03 of 6,982 | 13 of 40 |
| PHerc0800 | ATLAS-30K | 0.07 of 418,527 (0.16 in 1.1) | 0.00 of 16,634,989 (0.02 in 1.1) | 0.00 of 204,134 | 9 of 1036 |
| PHerc0813 | ATLAS-30K | 0.18 of 189,919 (0.23 in 1.1) | 0.02 of 180,333 (0.02 in 1.1) | 0.00 of 35,468 | 2 of 184 |
| PHerc0814 | ATLAS-30K | 0.24 of 200,654 (0.45 in 1.1) | 0.02 of 1,035,867 (0.05 in 1.1) | 0.00 of 60,098 | 27 of 314 |
| PHerc0826 | ATLAS-30K | 0.29 of 75,448 (0.81 in 1.1) | 0.00 of 11,449 (0.00 in 1.1) | 0.05 of 17,764 | 15 of 94 |
| PHerc0841 | ATLAS-30K | 0.18 of 311,067 (0.36 in 1.1) | 0.00 of 1,475,651 (0.03 in 1.1) | 0.01 of 69,125 | 15 of 357 |
| PHerc0846A | ATLAS-30K | 0.04 of 152,271 (0.08 in 1.1) | 0.07 of 86,537 (0.25 in 1.1) | 0.00 of 29,994 | 1 of 160 |
| PHerc0846B | ATLAS-30K | 0.03 of 121,069 (0.06 in 1.1) | 0.01 of 440,870 (0.10 in 1.1) | 0.00 of 29,640 | 0 of 154 |
| PHerc1203 | ATLAS-30K | 0.20 of 197,052 (0.38 in 1.1) | 0.02 of 1,088,006 (0.07 in 1.1) | 0.00 of 53,173 | 18 of 281 |
| PHerc1218 | ATLAS-30K | 0.21 of 283,456 (0.37 in 1.1) | 0.00 of 1,050,502 (0.03 in 1.1) | 0.01 of 68,116 | 12 of 356 |
| PHerc1299 | ATLAS-30K | 0.16 of 117,955 (0.29 in 1.1) | 0.06 of 100,310 (0.67 in 1.1) | 0.05 of 27,696 | 9 of 141 |
| PHerc1447 | ATLAS-30K | 0.04 of 471,428 (0.08 in 1.1) | 0.00 of 27,143,202 (0.02 in 1.1) | 0.00 of 206,582 | 8 of 1053 |
| PHerc1451 | ATLAS-30K | 0.11 of 184,304 (0.51 in 1.1) | 0.03 of 494,939 (0.04 in 1.1) | 0.00 of 36,893 | 1 of 194 |
| PHerc1545 | ATLAS-30K | 0.07 of 198,689 (0.18 in 1.1) | 0.02 of 959,317 (0.05 in 1.1) | 0.00 of 51,925 | 3 of 265 |
| PHerc1667 | ATLAS-30K | 0.00 of 72,176 (0.00 in 1.1) | 0.00 of 9,343 (0.00 in 1.1) | 0.00 of 18,850 | 0 of 97 |
| PHercMAN5 | ATLAS-30K | 0.08 of 50,721 (0.10 in 1.1) | 0.00 of 60,917 (0.00 in 1.1) | 0.03 of 9,778 | 8 of 52 |
| PHercMANB | ATLAS-30K | 0.07 of 331,440 (0.29 in 1.1) | 0.01 of 3,444,159 (0.04 in 1.1) | 0.01 of 113,074 | 24 of 604 |
| PHercParis3 | ATLAS-30K | 0.14 of 418,021 (0.26 in 1.1) | 0.00 of 14,441,478 (0.04 in 1.1) | 0.00 of 180,550 | 15 of 934 |
| PHerc0525 | Forrest | 0.70 of 961,766 (0.90 in 1.1) | 0.42 of 980,382 (0.52 in 1.1) | counted once |  |
| PHerc0608p | v3 along the sheets: a change of sheet within 24 voxels on 5.1 percent of the surface |  |  | counted once |  |
| PHerc1482p | Forrest | 0.82 of 329,773 (1.21 in 1.1) | 0.69 of 267,093 (0.87 in 1.1) | counted once |  |
| PHerc1585p | Forrest | 0.54 of 537,964 (1.12 in 1.1) | 0.62 of 601,365 (1.07 in 1.1) | counted once |  |
| PHerc1592p | Forrest | 0.53 of 1,238,238 (0.79 in 1.1) | 0.56 of 1,245,990 (0.77 in 1.1) | counted once |  |
| PHerc1756p | Forrest, Qual | 1.03 of 151,888 (1.31 in 1.1) | 0.62 of 176,445 (0.70 in 1.1) | counted once |  |
| cass94snumero | Forrest, Qual | 0.73 of 613,400 (0.90 in 1.1) | 0.41 of 656,641 (0.47 in 1.1) | counted once |  |
| PHercParis4 | published wraps | 2.73 of 3,076,452 (3.19 in 1.1) | 0.58 of 2,160,836 (0.67 in 1.1) | counted once |  |

The first two figures count the faults of both sides, theirs and ours. The third is ours alone: how often the two counts of a block contradict each other, before the crops of the last column were taken out.

## The reserved thirds

The 3D ink prize keeps back the highest third of 13 scrolls. 13 of the 13 are in this set, with crops from below that third. `python prove_reserved.py labels` reads every label file and compares the highest plane of any sheet, of the scan that v3 read for the count, and of the windows the net learned from with the first plane of that third:

```
scroll        crops  highest label  highest read by v3  highest of the net  reserved from  planes between
PHerc0125       431         13,055              13,151              10,728         13,894             743
PHerc0191       166         12,479              12,575              12,069         12,652              77
PHerc0211       745         11,327              11,423              11,103         12,944           1,521
PHerc0257       194         11,711              11,807              10,739         12,582             775
PHerc0268       150          9,599               9,695               9,567          9,889             194
PHerc0358       180          9,599               9,695               5,345          9,830             135
PHerc0800      1027         13,247              13,343              13,224         16,199           2,856
PHerc0813       182          9,215               9,311               9,184         11,329           2,018
PHerc0826        79          9,599               9,887               9,002         11,280           1,393
PHerc1203       263         11,160              11,231              10,903         12,652           1,421
PHerc1218       344         14,207              14,303              14,154         15,498           1,195
PHerc1447      1045         15,359              15,455              14,952         16,198             743
PHerc1545       262          9,983              10,079               9,579         13,974           3,895
No label, nothing the count read and no window of the net reaches a reserved third.
```

`blocks.csv` holds the piece of the scan that v3 read for every block, `reserved.csv` the first planes. None of the flat blocks is one of the 13 scrolls, and PHercParis4 is not either.
What v3 itself learned from is written on its own page. The organisers of the prize said on 2026-12-25 that v2 and v3 may be used.

## The net

`small_net.safetensors` holds a decoder on top of DINOVOL (g256, step 781,000, scrollprize on Hugging Face), which the rules of the prize allow. The backbone is used as it is published. The decoder learned from 1,842 windows of 128 voxels of this set, listed one by one in `small_net_windows.csv`, and from nothing else. PHerc1756p, PHerc0139 and PHerc0172, the papyri of the exam, are not among them.
Architecture, loss and augmentation are those of [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) by Qualzz (MIT). Thank you. Its weights were not used.

## Part by part

| part | scan | voxel, um | crops | cm2 | counted as | votes of the small net | sheets it was measured with |
|---|---|---:|---:|---:|---|---|---|
| PHerc0125 | 20250821151825 | 9.362 | 431 | 160 | 20 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0175A | 20250521115057 | 8.64 | 818 | 245 | 32 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0175B | 20250521125822 | 8.64 | 183 | 58 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0191 | 20250821151635 | 9.362 | 166 | 58 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0211 | 20250821151803 | 9.362 | 745 | 279 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0257 | 20250821151750 | 9.362 | 194 | 69 | 9 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0268 | 20251110183117 | 8.64 | 150 | 46 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0306B | 20250521133212 | 8.64 | 831 | 255 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0332 | 20251211183505 | 9.596 | 137 | 48 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0343 | 20250521140437 | 8.64 | 418 | 134 | 17 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0358 | 20250821151737 | 9.362 | 180 | 72 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0483A | 20250521140913 | 8.64 | 1,001 | 330 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0483B | 20251124083638 | 8.64 | 203 | 65 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0490A | 20250521151210 | 8.64 | 198 | 64 | 9 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0490B | 20250521151215 | 8.64 | 27 | 7 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0525 | 20261223084929 | 8.139 | 5,120 | 1,327 | whole block | yes | Forrest |
| PHerc0608p | 20261222180727 | 8.139 | 2,247 | 574 | whole block | no | none |
| PHerc0800 | 20250521135224 | 8.64 | 1,027 | 324 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0813 | 20250821151723 | 9.362 | 182 | 66 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0814 | 20250804134230 | 9.362 | 287 | 97 | 17 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0826 | 20250821151701 | 9.362 | 79 | 27 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0841 | 20250821151531 | 9.366 | 342 | 121 | 18 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0846A | 20250728152254 | 9.362 | 159 | 41 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc0846B | 20250804142305 | 9.362 | 154 | 48 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1203 | 20250820131727 | 9.362 | 263 | 98 | 12 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1218 | 20250521120456 | 8.64 | 344 | 117 | 15 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1299 | 20260309130042 | 9.596 | 132 | 45 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1447 | 20250521151220 | 8.64 | 1,045 | 362 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1451 | 20250521151225 | 8.64 | 193 | 61 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1482p | 20261223084738 | 8.141 | 1,962 | 518 | whole block | no | Forrest |
| PHerc1545 | 20250821151648 | 9.362 | 262 | 99 | 11 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1585p | 20261223084857 | 8.139 | 4,534 | 1,198 | whole block | yes | Forrest |
| PHerc1592p | 20261223090132 | 8.139 | 7,272 | 1,926 | whole block | yes | Forrest |
| PHerc1667 | 20251217075048 | 9.596 | 97 | 22 | 7 blocks of 768 voxels | no | ATLAS-30K |
| PHerc1756p | 20261223124147 | 8.139 | 836 | 224 | whole block | yes | Forrest, Qual |
| PHercMAN5 | 20260311104824 | 9.596 | 44 | 14 | 8 blocks of 768 voxels | no | ATLAS-30K |
| PHercMANB | 20260323091048 | 9.596 | 580 | 190 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHercParis3 | 20260427095331 | 9.6 | 919 | 419 | 40 blocks of 768 voxels | no | ATLAS-30K |
| PHercParis4 | 20260411134726 | 9.6 | 21,279 | 7,292 | whole scroll | no | published wraps |
| cass94snumero | 20261223085728 | 8.139 | 3,187 | 801 | whole block | yes | Forrest, Qual |
