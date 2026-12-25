# KOLLEMA

Numbered sheets of 40 Herculaneum papyri, for training models that have to keep two touching sheets apart.

![The same places in the scan, in ATLAS-30K and in KOLLEMA](images/hero.jpg)

*Left the scan, in the middle what ATLAS-30K labels there, on the right what KOLLEMA labels there. A colour is a sheet number, the space between two sheets is tinted where the label is trusted. The places were drawn by lot.*

https://github.com/user-attachments/assets/6e75b5a1-03a0-4382-940f-10eeb2763aa1

A kollema was one sheet of papyrus, glued to the next one to make a roll.

- **58,228 crops** of 192 voxels (8.14 to 9.60 um a voxel) from **40 papyri** (parts A and B of one papyrus counted apart, as ATLAS-30K does), **17,901 cm2** of sheet.
- In a crop every sheet that could be followed is drawn and has a number, 18 sheets pass through a crop on average. The number tells which sheet comes next.
- Between two neighbours the label is a phase that rises from 0 on one sheet to 1 on the next. 666,677 of these spaces are thinner than 20 voxels.
- Every sheet is a mesh too, 1,045,152 of them with normals and flat coordinates. One command makes them from the labels on your machine, so there is nothing more to download.
- Where there is no answer the label says so, and why.
- A table of 12,904,096 pairs of points: 2,329,120 on two sheets that touch, 10,574,976 on one sheet with the way along it.
- An exam on three papyri that are not in the training part, for any model, with one command.

![One crop of every papyrus](images/wall.jpg)

*One crop of every papyrus, drawn by lot from the better half of its crops. The figure behind the name is the number of sheets in the slice.*

## Try it

160 crops, 4 of every papyrus, with every program, the exam and the net, in 32 MB. Python 3.12 or newer:

```
curl -LO https://github.com/AndreasHad04/kollema/releases/latest/download/kollema_sample.zip
unzip kollema_sample.zip && cd kollema_sample && pip install -r requirements.txt
python windows.py labels my_windows --each 2
python exam.py --windows 16
```

The third line makes 78 training windows and reads the scan for them from the public bucket. That takes some minutes, and when it is started again it goes on where it stopped. The fourth is the exam without a model, that is chance.

With a CUDA card: set up [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) beside this folder as its README says, in the same Python, and come back.

```
export PYTHONPATH=$PWD/../atlas-mini-h:$PWD/../atlas-mini-h/villa/dinovol
python exam.py small_net.py --windows 16
python train.py my_windows my_net.safetensors --steps 400
NET=my_net.safetensors python exam.py small_net.py --windows 16 --name my_net
```

These are the exam for our net, a short training on those 78 windows, and the exam for the net that comes out of it. 400 steps take 98 seconds on an RTX PRO 6000. After them the net keeps 53, 23 and 29 of 100 touching pairs apart (PHerc1756p, PHerc0139, PHerc0172), in a fresh install with a newer torch 61, 31 and 23. 16 windows are few, so these numbers scatter: small_net.safetensors reads 79, 46 and 51 on them and 85.3, 67.7 and 49.6 on all 160. A second machine with a newer torch gave 85.3, 67.7 and 49.3.

## Why

A surface model rarely misses a sheet that lies alone. It fails where two sheets touch, it draws them as one. This set is made of such places: a crop is only in it when at least three spaces between neighbouring sheets are sure, and the label says which sheet is which.

The same small network (atlas-mini-h by Qualzz, same steps, same loss) was trained on ATLAS-30K and on KOLLEMA. Then every net was asked for pairs of points on surfaces that other people made: on PHerc1756p [surfaces that Qual published](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/), fitted on the predictions of his own net, on PHerc0139 and PHerc0172 the published wraps of the organisers. Of 100 pairs on two touching sheets, this many are kept apart while 90 of 100 pairs on one sheet still hang together:

| touching pairs kept apart, of 100, both points on papyrus | PHerc1756p | PHerc0139 | PHerc0172 |
|---|---:|---:|---:|
| small net trained on ATLAS-30K | 59.0 | 48.3 | 28.1 |
| small net trained on KOLLEMA | 81.2 | 68.8 | 50.3 |
| the net of this release, 12,000 steps | 85.3 | 67.7 | 49.6 |
| atlas-mini-h as published | 58.2 | 51.8 | 36.4 |
| AtlasTopoNet as published | 60.9 | 49.0 | 35.1 |
| winding surface model v3, source of the labels | 96.5 | 84.4 | 75.9 |
| the grey of the scan itself, no model | 10.5 | 12.8 | 10.3 |

These surfaces run through the air in places, and we found that in our own exam: on PHerc1756p, PHerc0139 and PHerc0172 the scan shows no papyrus at one point or both in 4, 13 and 29 of 100 one-sheet pairs. Such pairs do not count any more, by one rule for all three papyri and from the scan alone. With all pairs, the exam as it was before, every net reads lower:

| touching pairs kept apart, of 100, all pairs | PHerc1756p | PHerc0139 | PHerc0172 |
|---|---:|---:|---:|
| small net trained on ATLAS-30K | 54.2 | 30.0 | 9.9 |
| small net trained on KOLLEMA | 79.3 | 55.4 | 31.4 |
| the net of this release, 12,000 steps | 83.3 | 54.9 | 34.8 |
| atlas-mini-h as published | 53.9 | 37.2 | 17.6 |
| AtlasTopoNet as published | 57.1 | 32.3 | 17.1 |
| winding surface model v3, source of the labels | 95.8 | 75.5 | 55.4 |
| the grey of the scan itself, no model | 10.0 | 11.1 | 9.2 |

The rule: the scan is smoothed, its level between air and papyrus is Otsu's threshold over the 160 windows of a papyrus, and within 2.5 voxels of both points something has to be brighter than that. No model has a say. 9,189, 8,316 and 6,858 of 9,600 one-sheet pairs are left on the three papyri, and 9,214, 8,231 and 7,047 touching pairs. `python exam.py --check-pairs` finds the pairs again from the scan, `--all-pairs` gives the second table. The first two lines with another level between air and papyrus (PHerc1756p, PHerc0139 and PHerc0172):

| level | trained on ATLAS-30K | trained on KOLLEMA |
|---|---|---|
| 4 grey levels lower | 58.8, 47.6 and 26.4 | 81.1, 68.3 and 49.3 |
| 4 grey levels higher | 59.2, 49.1 and 30.3 | 81.3, 69.3 and 51.5 |

The first two lines of the big tables are the fair comparison: one net, 3,000 steps, about as many windows, the mean of three runs, and two runs of one line differ by 2.5 points at most. Both sets got the targets of the trainer of atlas-mini-h, where only what lies near a labelled sheet, or is dark, has an answer. PHerc0139 and PHerc0172 have no labels here and were taken out of ATLAS-30K for this test, PHerc1756p was left out of both. The windows of the second line are the best of five ways that we tried, and this exam chose among them, when all pairs still counted. Both readings choose the same. [All five](#what-we-tried) keep more sheets apart than the first line, on every papyrus.

![What the nets see](images/nets.jpg)

*One window of 128 voxels from every exam papyrus. A colour is a piece of the net's surface that hangs together at the level where 90 of 100 pairs on one sheet hold, so two sheets in one colour are joined. Nobody picked the windows: all windows of a papyrus were put in order by how many more touching pairs the second net keeps apart than the first, and the one in the middle is shown. Counted are pairs with both points on papyrus.*

The net of this release learned for 12,000 steps from 6,000 windows in proportion to the crops. Its length was fixed before it started. It stands beside atlas-mini-h as published (20,000 steps) and answers one question only: which net to download. The two published nets learned from ATLAS-15K, the smaller set before ATLAS-30K. It holds 1,178 patches of PHerc0139, so they had seen that papyrus and ours had not.

PHerc1756p leans towards us: six of the papyri our net learned from were scanned in the same way. On PHerc1756p the places where v3 sees a surface of Qual change to the next sheet are left out, because a net would be marked wrong there for being right. Without this filter both lines read lower and the order stays: 40.6 for the net trained on ATLAS-30K, 62.2 for the one trained on KOLLEMA. Winding surface model v3 is the much larger model that the labels come from, its line shows how far there still is to go for a small one.

|  | ATLAS-30K | KOLLEMA |
|---|---:|---:|
| papyri | 36 | 40 |
| sheet surface, cm2 | 3,223 (with overlap) | 17,901 |
| labelled pieces of sheet in a window of 128 voxels | 4.2 | 9.8 |
| voxels of such a window with an answer, percent | 36 | 70 |
| sheets with a number | none | all |
| pairs of points on two touching sheets | none | 2,329,120 |
| pairs of places on one sheet with the way along it | 587,529 | 10,574,976 |
| that way in mm, median and longest | 50 and 353 | 24 and 216 |
| meshes with normals and flat coordinates | 29,359 | 1,045,152 |
| mean size of a mesh, cm2 | 0.11 | 0.020, a sheet ends where the crop ends |
| change of a length on the flat piece, percent, median and 99 of 100 triangles | 2.3 and 43.0 | 0.3 and 2.6 |
| traced fibres | 101,264 | none |

ATLAS-30K is the work of Qual (MIT) and was the reason to make this. 34 of the papyri here are in ATLAS-30K too, and in 32 of them the blocks were put where it has many patches. Its surfaces measure these labels and are not in them.

## Use

`pip install -r requirements.txt` with Python 3.12 or newer. The labels alone need only numpy.

```python
import sheets
q = sheets.labels("labels/PHerc0125/PHerc0125_z10752_y04800_x05184.npz")
q["phase"], q["number"], q["code"]                          # three arrays of 192 x 192 x 192, axes z y x
ct = sheets.scan("PHerc0125", (10752, 4800, 5184))          # the same crop of the public scan
```

`code` is 1 where the label is trusted, 2 where two numbers contradict each other, 3 where the papyrus between two sheets does not weigh one sheet, 4 where the surface may change from one sheet to the next, 5 where the surface is as smooth as a sample holder, 0 where there is no answer.

Every sheet of a crop as a mesh:

```python
for m in sheets.meshes("labels/PHerc0125/PHerc0125_z10752_y04800_x05184.npz"):
    m["number"], m["xyz"], m["faces"], m["normals"], m["flat"], m["code"]
```

`xyz` are the vertices in voxels of the scan (x y z), one every 2 voxels, where the phase is whole. `normals` point to the sheet with the next higher number, `flat` is the place on the unrolled piece in voxels, `code` says for every vertex how far the space on its two sides is trusted. Where the label has a hole the mesh has one. It takes about a second a crop and needs scipy.

```
python meshes.py labels my_meshes --part PHerc0125
python meshes.py labels my_atlas --part PHerc0125 --atlas
python meshes.py labels my_segments --part PHerc0125 --tifxyz
```

The first writes the meshes of a part as npz files. The second writes its trusted sheets as the two tables of ATLAS-30K, with the same columns, types and meanings, so that programs written for that set read them (needs `pip install pyarrow`). The third writes a folder a sheet that VC3D opens.

```
python windows.py labels my_windows --n 2000
python pairs.py labels pairs.csv.gz
python exam.py my_model.py
```

The first line makes windows of 128 voxels for train.py and for the trainer of atlas-mini-h, the second draws the table of pairs again from the labels, the third is the exam for your model. For the whole set clone this repository and unpack the archives beside the programs, each one brings its part of `labels/`. The folder of the sample has a crops.csv of its own with its 160 crops, so the archives do not belong there.

In pairs.csv.gz `apart` is 0 for two points on one sheet and 1 for two sheets that touch. `straight_voxels` is the straight line between them, `along_voxels` and `along_mm` the way along the sheet. For two points in one crop that is the shortest way over the mesh, round its holes. For two crops (seven flat blocks and PHercParis4) it is the length of the line on the large flat sheet that both lie on, across its holes (pieces.npz holds the measure of these sheets).

`my_model.py` needs one function `predict(scan)`. The scan crops come from the public bucket. For PHerc1756p the exam holds no coordinates, only the numbers of the nodes, and reads the 156 files of Qual from his public address, once (119 MB). If that address does not answer, the exam says so and goes on with the other two papyri.

| file | what it holds |
|---|---|
| kollema_sample.zip (32 MB) | 160 crops, 4 of every papyrus, with every program, the exam and the net |
| labels_*.zip (6.1 GB in 42 files) | one papyrus a file, PHercParis4 in 3, at most 1 GB each. To unpack beside the programs |
| pairs.csv.gz | 12,904,096 pairs of points |
| archives.csv, SHA256SUMS | content, size and hash of every download, the most useful first |
| crops.csv, volumes.csv | the crops, and the address of every scan |
| sheets.py, requirements.txt | the loader, 52 lines, and what it needs |
| windows.py, pairs.py | training windows and pairs from the labels |
| meshes.py | every sheet as a mesh, tables for programs of ATLAS-30K, folders for VC3D |
| exam.py, exam/ | the exam and its points |
| train.py | the training of the small net |
| CARD.md | the set on one page |
| ANCESTRY.md, prove_reserved.py, blocks.csv, reserved.csv, small_net_windows.csv | where every label comes from, and the proof for the reserved thirds |
| small_net.safetensors, small_net.py | atlas-mini-h trained on this set |
| kollema_film_4k.mp4 (81 MB) | the film in 4K |

`crops.csv` names every crop with its scan, its place, its split (train, val, test) and how much of it is trusted. PHerc1756p is the test part, one block of 1,024 voxels in ten is val. Its columns `sheets` and `touching` count what passes through the crop. A label file holds a few sheets more, up to 32 voxels outside, because the phase at the border needs them.

## How the labels were made

1. Winding surface model v3 of the Vesuvius Challenge reads the scan in overlapping crops. Inside one crop it says how many sheets lie between two places.
2. Every crop votes. Votes along a sheet say "one sheet", votes across say "the next one or a later one". One number a place is found for a whole block at once, so that as few votes as possible are broken. In five of the seven flat blocks a small net of ours votes too, on pairs of points across a hole. It learned from surfaces that Forrest published of three of them and never voted in a block it had learned from.
3. Surfaces are drawn where the number is whole. Where a surface steps from one sheet to the next it is cut, and pieces that go on at the same height are put together. Then the sheets of a crop are numbered in their order.
4. The papyrus between two neighbours is weighed in the scan. If it does not weigh one sheet, there may be a sheet that nobody saw, and the space gets code 3.

No sheet was traced and no point was marked by hand. [ANCESTRY.md](ANCESTRY.md) says for every part which scan and which model it comes from and what is left of other people's work. The program that finds the numbers is not part of this release.

## How good they are

The labels are computed, this is a first pass. On 39 of the 40 papyri they were held against surfaces that other people published, and the table shows how often the two disagree.

How often do the surfaces of other people disagree? Two points on one of their sheets should carry one number here, two points on two of their sheets that touch should carry two. Trusted places only:

| part | checked with | one sheet of theirs, two numbers here, of 100 pairs | two sheets of theirs, one number here, of 100 pairs |
|---|---|---:|---:|
| 32 papyri | ATLAS-30K (Qual) | 0.26 | 0.05 |
| PHerc0525 | Forrest | 0.90 | 0.52 |
| PHerc0608p | no surfaces of others known to us. v3, asked along the sheets, sees a change of sheet within 24 voxels on 5.1 percent of the surface (code 4) | | |
| PHerc1482p | Forrest | 1.21 | 0.87 |
| PHerc1585p | Forrest | 1.12 | 1.07 |
| PHerc1592p | Forrest | 0.79 | 0.76 |
| PHerc1756p | Forrest, Qual | 1.32 | 0.70 |
| cass94snumero | Forrest, Qual | 0.90 | 0.47 |
| PHercParis4 | published wraps | 3.19 | 0.67 |

The 32 papyri one by one stand in [ANCESTRY.md](ANCESTRY.md), from 0.00 (PHerc0490B) to 0.81 (PHerc0826) of 100 pairs on one sheet. Every block of these papyri was counted twice, and a crop is only in the set when both counts give it the same label: 341 of 12,132 crops were taken out. Before that the two counts contradicted each other on 0.01 of 100 pairs.

- These surfaces have mistakes of their own, so the shares are the faults of both sides together.
- The labels come through one model. Where v3 sees one sheet instead of two everywhere, the label does too. The weight of the papyrus (code 3) catches a part of that.
- A number holds inside a crop. In the next crop the same sheet can have another number. In PHercParis4 the numbers are the turns of the scroll.
- PHercParis4 is the weakest part. Of the 43,826 crops that surfaces of others cross, 2,065 have more than 5 of 100 pairs numbered otherwise, and 1,425 of those lie in PHercParis4.
- The highest third of the 13 scrolls that the 3D ink prize keeps back is not touched, not by a label, not by what v3 read for the count, not by the net. `python prove_reserved.py labels` shows it from the files.

Meshes and ways, checked on crops drawn by lot, 1,587 of them for the meshes:

- The vertices lie where number plus phase is whole, to 0.01 voxels in 99 of 100. The normals differ from the gradient of number plus phase by 1.4 and 3.3 degrees (median and 90 of 100).
- None of 304,734,378 triangles is turned over on the flat piece, and no face lies over one of 61,016 holes. A length changes by 0.3 and 2.6 percent on the flat piece (median and 99 of 100 triangles), by the same rule 2.3 and 43.0 on 2,958 patches of ATLAS-30K.
- Where both sets have the same sheet on the same scan the normals differ by 2.5 and 5.3 degrees (median and 90 of 100, 1,042,012 vertices of ATLAS-30K).
- The shortest ways in one crop agree with an exact method (Mitchell, Mount and Papadimitriou, pygeodesic) within 0.2 percent on 98 of 100 pairs (2,364 pairs). The ways between two crops agree with it within 0.6 percent on 90 of 100 pairs in the seven flat blocks and within 5.5 in PHercParis4, counted where the line crosses no hole.
- 693 pairs of ATLAS-30K have both centres on one of our large pieces of PHercParis4. Our way is 0.996 times theirs (median, and 90 of 100 lie in 0.96 to 1.01).

## What we tried

Five ways to make training windows from our labels, each with the same net and 3,000 steps, read in the same exam. Each of its three papyri alone would have chosen the first way, in both readings, so the other two test that choice. The table counts pairs with both points on papyrus. The last line is a control: the patches of ATLAS-30K at our places. It shows that the places alone do not help.

| training windows | PHerc1756p | PHerc0139 | PHerc0172 | runs |
|---|---:|---:|---:|---:|
| as for ATLAS-30K, the second line above | 81.2 | 68.8 | 50.3 | 3 |
| the same places, only as many labelled sheets as a window of ATLAS-30K has | 77.3 | 64.1 | 47.3 | 1 |
| the same places, the space between two sheets as background | 77.1 | 63.1 | 44.9 | 3 |
| the space between two sheets as background, as many windows from every papyrus | 74.4 | 61.2 | 45.3 | 3 |
| the same, only the 32 papyri with blocks at the places of ATLAS-30K, labels of the first count | 72.0 | 61.7 | 44.7 | 3 |
| control: the patches of ATLAS-30K themselves, at the places of the line above | 52.6 | 44.1 | 19.6 | 3 |

## Where it comes from

- Labels, tables, code and the net: MIT, copyright Andreas Hadjinicolaou. LICENSE names the files that stand under another licence.
- The scans are not in here. The loader reads them from the public bucket. They keep their own licence (CC BY-NC 4.0, Vesuvius Challenge and EduceLab), and so do the pictures above, because they show scan data.
- The first labels come from winding surface model v3 (scrollprize, Hugging Face). Its page states no licence.
- The small net is [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) (Qualzz, MIT) with a decoder trained on this set, and the file here holds that decoder alone. Its backbone is DINOvol of the Vesuvius Challenge, read from [Hugging Face](https://huggingface.co/scrollprize/g256_compassrope_qknorm_step_781000) and checked by its hash. That page states no licence.
- The points of the exam on PHerc1756p lie on surfaces that Qual published ([sandwich-v5](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/), no licence stated), fitted on the predictions of his own net. This repository holds none of his coordinates. Where winding surface model v3 sees one of his surfaces change to the next sheet, 24 voxels on both sides are left out. 76 of 100 points also lie within 2.5 voxels of the surfaces that Forrest published there, which are not in this release.
- The points on PHerc0139 and PHerc0172 lie on the published wraps of the organisers and stand under the licence of that data, CC BY-NC 4.0.
- The labels were measured with ATLAS-30K, with surfaces of PHerc1756p and cass94snumero by Qual, of six flat blocks by Forrest, and with the published wraps of PHercParis4. [ANCESTRY.md](ANCESTRY.md) lists every source with its licence and where that licence is written.
