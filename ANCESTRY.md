# Where these labels come from

Every label was computed from the public scans. The model behind all of them is winding surface model v3 of the Vesuvius Challenge (scrollprize, Hugging Face). In five of the seven flat blocks a small net of ours had votes too, and that net learned from surfaces that Forrest published. No sheet was traced by hand, no point was marked by hand.

## The chain

1. **Scan.** The volumes in the table below, read from the public bucket.
2. **Winding surface model v3** reads them in crops of 192 voxels, one crop every 96. In a crop its phase says how many sheets lie between two places.
3. **The count.** All crops of a block vote, one cut through the whole graph gives every place its number. This is our own program. It has no training data.
4. **Surfaces** are drawn where the number is whole. Where one steps from one sheet to the next it is cut, pieces that go on at the same height are put together, and the sheets of a crop are numbered in their order.
5. **Doubt.** The papyrus between two neighbours is weighed in the scan (code 3), surface without fibres is taken for the sample holder (code 5). In the flat blocks v3 is asked once more along every sheet, and where it sees a change to the next sheet, 24 voxels on both sides get code 4. In PHercParis4 code 4 stands where the count contradicts itself or the surface leaves its layer in the scan. These are rules, none of them was trained.
6. **Two counts.** Every block of the 32 papyri was counted twice. The labels come from the second count. A crop stays only when the first count gives it the same label on 99 of 100 places, 341 of 12,132 crops did not. `blocks.csv` says for every block how far its counts agree.
7. **A crop stays** when at least three spaces between neighbouring sheets are sure and 35 of 100 of its volume lie in such spaces.

## What is left of other people's work

| where | what | what it is not |
|---|---|---|
| the 32 papyri counted in blocks, all of them also in ATLAS-30K (Qual) | the places. The blocks lie where ATLAS-30K has the most patches | no surface, number or direction of ATLAS-30K is in a label. The way the sheets of a block face is taken from the scan. An earlier count of the same blocks took it from ATLAS-30K, and that count has one say left: a crop on which its label is another one is not in the set |
| PHerc1756p, PHerc1585p, cass94snumero, PHerc0525, PHerc1592p | votes. A small net of ours says for a pair of points across a hole whether they lie on one sheet or on two. It learned from the surfaces that Forrest published for the first three | it never voted in a block it had learned from. PHerc0608p and PHerc1482p have no such votes |
| all parts | the measuring. How often surfaces of others and these labels disagree was counted with ATLAS-30K, with the surfaces of Forrest and Qual and with the published wraps. A few settings were picked by such counts: the prices of the count in the flat blocks (each on other blocks), for PHercParis4 about ten settings of the count and the limits of its code 4 on its hand annotations, and in the wide part how many crops of v3 have to agree on a place and how far pieces may lie apart when they are put together | no crop was taken out or changed because a surface of somebody else disagreed |

The next version can pick its blocks by the share of papyrus in the scan. Then nothing of ATLAS-30K is left in the labels.

## Every source and its licence

| in this release | what of others is in it | licence of that | where it is written |
|---|---|---|---|
| labels_*.zip, pairs.csv.gz, crops.csv | computed from the scans and from what winding surface model v3 says about them. No voxel of a scan, no weight of the model, no surface of somebody else | scans CC BY-NC 4.0, model none stated | [LICENSE.txt](https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/LICENSE.txt) of the open data bucket, [page of the model](https://huggingface.co/scrollprize/winding_surface_model_v3) |
| blocks.csv | the places, picked where ATLAS-30K has many patches | MIT | [page of ATLAS-30K](https://huggingface.co/datasets/Qualzz20/ATLAS-30K) |
| volumes.csv, reserved.csv | addresses of the scans, their number of planes, the rule for the reserved third | facts | open data bucket, [prize page](https://scrollprize.org/prizes) |
| exam/PHerc0139.npz, exam/PHerc0172.npz | points on 37 and 44 wraps that the organisers published | CC BY-NC 4.0 | LICENSE.txt of the open data bucket |
| exam/PHerc1756p.npz | node numbers, file names and hashes of surfaces that Qual published. No coordinate | none stated | [README of his upload](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/README.md) |
| windows.py | follows targets() of atlas-mini-h | MIT | [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) |
| small_net.safetensors, small_net.py, train.py | a decoder in the form of atlas-mini-h, trained here with its loss and its augmentation | MIT | [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) |
| exam_reference.json | results of atlas-mini-h, AtlasTopoNet and winding surface model v3 in the exam, numbers only | MIT, MIT, none stated | [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h), [AtlasTopoNet](https://huggingface.co/LeeXiangNO1/atlas-topo-net), [model v3](https://huggingface.co/scrollprize/winding_surface_model_v3) |
| images/hero.jpg, images/wall.jpg, images/nets.jpg | scan data, in the first also labels of ATLAS-30K, in the last also what atlas-mini-h sees | CC BY-NC 4.0, MIT | as above |
| sheets.py, pairs.py, exam.py, prove_reserved.py | nothing | | |

Read by the programs or used on the way, and not in this release:

| what | for what | licence | where it is written |
|---|---|---|---|
| [backbone of the small net](https://huggingface.co/scrollprize/g256_compassrope_qknorm_step_781000), DINOvol g256 step 781,000 | read from Hugging Face by small_net.py and checked by its hash | none stated | its page has no licence and no README |
| [surfaces of PHerc1756p](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/) by Qual | read from his address by exam.py and checked by their hashes. He fitted them on the predictions of his own net | none stated | README of his upload |
| surfaces of PHerc1756p, PHerc1585p and cass94snumero by Forrest | the small net that votes in five flat blocks learned from them | none stated | [his uploads](https://dl.ash2txt.org/community-uploads/forrest/) hold no README and no licence |
| ATLAS-30K, surfaces of six flat blocks by Forrest, of cass94snumero by Qual | measuring | MIT, none stated, none stated | as above, [README of cass94snumero](https://dl.ash2txt.org/community-uploads/qual/cass94snumero/sandwich-cass94/README.md) |
| published wraps and hand annotations of PHercParis4 | measuring, and a few settings of that part | CC BY-NC 4.0 | LICENSE.txt of the open data bucket |

## Errors, papyrus by papyrus

| part | measured with | one sheet of theirs, two numbers here, percent of pairs | two sheets of theirs, one number here, percent of pairs | two counts contradict, percent of pairs | crops taken out because the counts differ |
|---|---|---:|---:|---:|---:|
| PHerc0125 | ATLAS-30K | 0.37 of 404,157 | 0.18 of 1,162,166 | 0.00 of 85,360 | 8 of 439 |
| PHerc0175A | ATLAS-30K | 0.04 of 692,378 | 0.01 of 2,240,116 | 0.00 of 159,070 | 5 of 823 |
| PHerc0175B | ATLAS-30K | 0.05 of 188,134 | 0.01 of 389,360 | 0.00 of 35,197 | 0 of 183 |
| PHerc0191 | ATLAS-30K | 0.55 of 138,620 | 0.43 of 574,961 | 0.01 of 31,690 | 3 of 169 |
| PHerc0211 | ATLAS-30K | 0.46 of 440,143 | 0.12 of 4,230,033 | 0.04 of 155,417 | 69 of 814 |
| PHerc0257 | ATLAS-30K | 0.51 of 178,421 | 0.15 of 505,161 | 0.02 of 39,592 | 13 of 207 |
| PHerc0268 | ATLAS-30K | 0.22 of 169,896 | 0.02 of 574,546 | 0.00 of 29,667 | 1 of 151 |
| PHerc0306B | ATLAS-30K | 0.07 of 488,538 | 0.04 of 3,486,563 | 0.01 of 169,936 | 52 of 883 |
| PHerc0332 | ATLAS-30K | 0.15 of 146,154 | 0.11 of 243,520 | 0.00 of 26,554 | 0 of 137 |
| PHerc0343 | ATLAS-30K | 0.46 of 401,786 | 0.05 of 1,216,934 | 0.00 of 81,598 | 0 of 418 |
| PHerc0358 | ATLAS-30K | 0.34 of 202,305 | 0.05 of 159,312 | 0.00 of 34,524 | 0 of 180 |
| PHerc0483A | ATLAS-30K | 0.28 of 869,891 | 0.02 of 1,649,939 | 0.01 of 196,773 | 5 of 1006 |
| PHerc0483B | ATLAS-30K | 0.17 of 225,626 | 0.01 of 708,712 | 0.00 of 39,174 | 1 of 204 |
| PHerc0490A | ATLAS-30K | 0.40 of 181,728 | 0.08 of 462,102 | 0.00 of 38,782 | 4 of 202 |
| PHerc0490B | ATLAS-30K | 0.00 of 29,864 | 0.00 of 9,588 | 0.03 of 6,982 | 13 of 40 |
| PHerc0800 | ATLAS-30K | 0.16 of 476,279 | 0.02 of 5,594,473 | 0.00 of 204,134 | 9 of 1036 |
| PHerc0813 | ATLAS-30K | 0.23 of 209,410 | 0.02 of 200,625 | 0.00 of 35,468 | 2 of 184 |
| PHerc0814 | ATLAS-30K | 0.45 of 226,633 | 0.05 of 1,186,168 | 0.00 of 60,098 | 27 of 314 |
| PHerc0826 | ATLAS-30K | 0.81 of 83,542 | 0.00 of 13,100 | 0.05 of 17,764 | 15 of 94 |
| PHerc0841 | ATLAS-30K | 0.36 of 340,888 | 0.03 of 1,518,448 | 0.01 of 69,125 | 15 of 357 |
| PHerc0846A | ATLAS-30K | 0.08 of 167,372 | 0.25 of 95,364 | 0.00 of 29,994 | 1 of 160 |
| PHerc0846B | ATLAS-30K | 0.06 of 130,749 | 0.10 of 508,833 | 0.00 of 29,640 | 0 of 154 |
| PHerc1203 | ATLAS-30K | 0.38 of 221,149 | 0.07 of 1,238,539 | 0.00 of 53,173 | 18 of 281 |
| PHerc1218 | ATLAS-30K | 0.37 of 318,247 | 0.03 of 1,064,035 | 0.01 of 68,116 | 12 of 356 |
| PHerc1299 | ATLAS-30K | 0.29 of 131,347 | 0.67 of 127,259 | 0.05 of 27,696 | 9 of 141 |
| PHerc1447 | ATLAS-30K | 0.08 of 507,668 | 0.02 of 8,474,730 | 0.00 of 206,582 | 8 of 1053 |
| PHerc1451 | ATLAS-30K | 0.51 of 199,534 | 0.04 of 553,411 | 0.00 of 36,893 | 1 of 194 |
| PHerc1545 | ATLAS-30K | 0.18 of 227,003 | 0.05 of 1,117,488 | 0.00 of 51,925 | 3 of 265 |
| PHerc1667 | ATLAS-30K | 0.00 of 80,698 | 0.00 of 10,148 | 0.00 of 18,850 | 0 of 97 |
| PHercMAN5 | ATLAS-30K | 0.10 of 55,334 | 0.00 of 66,579 | 0.03 of 9,778 | 8 of 52 |
| PHercMANB | ATLAS-30K | 0.29 of 361,313 | 0.04 of 1,988,917 | 0.01 of 113,074 | 24 of 604 |
| PHercParis3 | ATLAS-30K | 0.26 of 487,170 | 0.04 of 5,609,875 | 0.00 of 180,550 | 15 of 934 |
| PHerc0525 | Forrest | 0.90 of 1,192,615 | 0.52 of 1,190,706 | counted once | |
| PHerc0608p | v3 along the sheets: a change of sheet within 24 voxels on 5.1 percent of the surface | | | counted once | |
| PHerc1482p | Forrest | 1.21 of 459,037 | 0.87 of 348,904 | counted once | |
| PHerc1585p | Forrest | 1.12 of 1,058,718 | 1.07 of 1,049,828 | counted once | |
| PHerc1592p | Forrest | 0.79 of 1,581,815 | 0.76 of 1,552,639 | counted once | |
| PHerc1756p | Forrest, Qual | 1.32 of 177,206 | 0.70 of 203,987 | counted once | |
| cass94snumero | Forrest, Qual | 0.90 of 697,087 | 0.47 of 732,688 | counted once | |
| PHercParis4 | published wraps | 3.19 of 3,389,341 | 0.67 of 2,364,782 | counted once | |

The first two figures count the faults of both sides, theirs and ours. The third is ours alone: how often the two counts of a block contradict each other, before the crops of the last column were taken out.

## The reserved thirds

The 3D ink prize keeps back the highest third of 13 scrolls. 13 of the 13 are in this set, with crops from below that third. `python prove_reserved.py labels` reads every label file and compares the highest plane of any sheet, of the scan that v3 read for the count, and of the windows the net learned from with the first plane of that third:

```
scroll        crops  highest label  highest read by v3  highest of the net  reserved from  planes between
PHerc0125       431         13,055              13,151              13,017         13,894             743
PHerc0191       166         12,479              12,575              12,446         12,652              77
PHerc0211       745         11,327              11,423              11,090         12,944           1,521
PHerc0257       194         11,711              11,807              11,313         12,582             775
PHerc0268       150          9,599               9,695               9,578          9,889             194
PHerc0358       180          9,599               9,695               5,173          9,830             135
PHerc0800      1027         13,247              13,343              13,220         16,199           2,856
PHerc0813       182          9,215               9,311               9,192         11,329           2,018
PHerc0826        79          9,599               9,887               9,556         11,280           1,393
PHerc1203       263         11,160              11,231              11,111         12,652           1,421
PHerc1218       344         14,207              14,303              13,607         15,498           1,195
PHerc1447      1045         15,359              15,455              15,147         16,198             743
PHerc1545       262          9,983              10,079               9,946         13,974           3,895
No label, nothing the count read and no window of the net reaches a reserved third.
```

`blocks.csv` holds the piece of the scan that v3 read for every block, `reserved.csv` the first planes. None of the flat blocks is one of the 13 scrolls, and PHercParis4 is not either.
What v3 itself learned from is written on its own page. The organisers of the prize said on 2026-12-25 that v2 and v3 may be used.

## The net

`small_net.safetensors` holds a decoder on top of DINOVOL (g256, step 781,000, scrollprize on Hugging Face), which the rules of the prize allow. The backbone is used as it is published. The decoder learned from 6,000 windows of 128 voxels of this set, listed one by one in `small_net_windows.csv`, and from nothing else. PHerc1756p, PHerc0139 and PHerc0172, the papyri of the exam, are not among them.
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
