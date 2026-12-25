# KOLLEMA

An experiment in numbering every sheet of 40 Herculaneum papyri, to train surface models. It is a first pass and there are errors in it.

![Three crops of this set, the scan beside the labels, with the jumps circled](images/hero.jpg)

*Three crops drawn by lot, left the scan, right the labels. A colour is a sheet number, the space between two sheets is tinted where the label is trusted. Every one of the three has places where a number leaves its sheet. They are circled.*

## Why

Where papyrus is pressed, a surface model often draws two touching sheets as one, because its labels never say which sheet lies beside which. I wanted to know whether a computer can number every sheet in a crop well enough to train on it. (A kollema was one sheet of papyrus, glued to the next one to make a roll.)

## What I tried

1. Winding surface model v3 of the Vesuvius Challenge reads the scan in overlapping crops. Inside one crop it says how many sheets lie between two places.
2. Every crop votes. Votes along a sheet say "one sheet", votes across say "the next one or a later one". One number a place is found for a whole block at once, so that as few votes as possible are broken. In five of the seven flat blocks a small net of mine votes too, on pairs of points across a hole. It learned from surfaces that Forrest published of three of them and never voted in a block it had learned from.
3. Surfaces are drawn where the number is whole. Where a surface steps from one sheet to the next it is cut, and pieces that go on at the same height are put together. Then the sheets of a crop are numbered in their order.
4. The papyrus between two neighbours is weighed in the scan. If it does not weigh one sheet, there may be a sheet that nobody saw, and the space gets code 3.

No sheet was traced and no point was marked by hand. [ANCESTRY.md](ANCESTRY.md) says for every part which scan and which model it comes from and what is left of other people's work. The program that finds the numbers is not part of this release.

## What came out

For the most part the lines follow the sheets. But numbers still jump onto the next sheet, see [below](#where-it-fails).

- 58,228 crops of 192 voxels (8.14 to 9.60 um a voxel) from 40 papyri (parts A and B of one papyrus counted apart), 17,901 cm2 of sheet.
- In a crop every sheet that could be followed is drawn and has a number, 18 sheets pass through a crop on average. The number tells which sheet comes next.
- Between two neighbours the label is a phase that rises from 0 on one sheet to 1 on the next. 666,677 of these spaces are thinner than 20 voxels.
- Every sheet is a mesh too, 1,045,152 of them with normals and flat coordinates. One command makes them from the labels on your machine, so there is nothing more to download.
- Where there is no answer the label says so, and why.
- A table of 12,904,096 pairs of points: 2,329,120 on two sheets that touch, 10,574,976 on one sheet with the way along it. Those of two crops are not to be used yet, see [below](#where-it-fails).
- A small exam for surface models that asks how often two touching sheets are joined. It is my own test, [EXAM.md](EXAM.md) says how it works and what it cannot see.

![One crop of every papyrus](images/wall.jpg)

*One crop of every papyrus, drawn by lot from the better half of its crops, so the average looks worse. The figure behind the name is the number of sheets in the slice.*

## Where it fails

- Numbers jump onto the next sheet where the layers are pressed or fan out. In PHerc1218 the short pink end lies on another sheet, and the yellow piece near the bottom lies on the sheet that is blue next to it. In PHerc0814 a yellow piece lies one sheet too high. In PHerc0306B the yellow line steps over at the kink.
- The code for trusted places does not catch all of them. Three of the circled places count as trusted: the pink end, the piece that lies too high and the kink.
- I went through 30 crops one by one, drawn by lot and enlarged. 19 of them have a clear jump, and in 15 it lies in a place that counts as trusted. A sheet cannot move by the thickness of a whole sheet within a few voxels, so the next version marks a number that does as not sure (code 4). Then I go through 30 other crops, and that count will stand here, good or bad.
- **Please do not use the pairs of two crops yet** (`far` in pairs.csv.gz, 8,246,503 of the 10,574,976 pairs on one sheet). They follow one large sheet over several crops, and that sheet can change its layer on the way. How often is not settled: surfaces that other people published put it between 2 and 16 of 100 pairs, depending on the block and on whose surfaces I ask, and those surfaces change layers in places too. In the 20 places of cass94snumero that I looked at in the scan 11 could not be told. The pairs inside one crop (`near`) follow a mesh and are much better, 0.3 to 5 of 100 by the same surfaces. The next version draws the `far` ones only through trusted places or leaves them out. I had checked how long these ways are, but not whether both ends lie on one sheet.
- The labels come through one model. Where v3 sees one sheet instead of two everywhere, the label does too.
- PHercParis4 is the weakest part.

So it is something to pretrain on or to mix with cleaner labels, not ground truth. If you see a bad place, an issue with the name of the crop helps.

## How I measured

On 39 of the 40 papyri I held the labels against surfaces that other people published. Two points on one of their sheets should carry one number here, two points on two of their sheets that touch should carry two. The table counts how often that is not so, in trusted places. These numbers sound better than the labels are: where nobody had a surface nothing was counted, and those are often the places that are hardest to follow. They also count pairs, not crops, so a jump at the end of a sheet hardly shows.

| part | checked with | one sheet of theirs, two numbers here, of 100 pairs | two sheets of theirs, one number here, of 100 pairs |
|---|---|---:|---:|
| 32 papyri | ATLAS-30K (Qual) | 0.26 | 0.05 |
| PHerc0525 | Forrest | 0.90 | 0.52 |
| PHerc0608p | no surfaces of others known to me. v3, asked along the sheets, sees a change of sheet within 24 voxels on 5.1 percent of the surface (code 4) | | |
| PHerc1482p | Forrest | 1.21 | 0.87 |
| PHerc1585p | Forrest | 1.12 | 1.07 |
| PHerc1592p | Forrest | 0.79 | 0.76 |
| PHerc1756p | Forrest, Qual | 1.32 | 0.70 |
| cass94snumero | Forrest, Qual | 0.90 | 0.47 |
| PHercParis4 | published wraps | 3.19 | 0.67 |

The 32 papyri one by one stand in [ANCESTRY.md](ANCESTRY.md), from 0.00 (PHerc0490B) to 0.81 (PHerc0826) of 100 pairs on one sheet.

- These surfaces have mistakes of their own, so the shares are the faults of both sides together.
- A number holds inside a crop. In the next crop the same sheet can have another number. In PHercParis4 the numbers are the turns of the scroll.
- PHercParis4 is the weakest part. Of the 43,826 crops that surfaces of others cross, 2,065 have more than 5 of 100 pairs numbered otherwise, and 1,425 of those lie in PHercParis4.
- The highest third of the 13 scrolls that the 3D ink prize keeps back is not touched, not by a label, not by what v3 read for the count, not by the net. `python prove_reserved.py labels` shows it from the files.

Meshes and ways, checked on crops drawn by lot, 1,587 of them for the meshes:

- The vertices lie where number plus phase is whole, to 0.01 voxels in 99 of 100. The normals differ from the gradient of number plus phase by 1.4 and 3.3 degrees (median and 90 of 100).
- None of 304,734,378 triangles is turned over on the flat piece, and no face lies over one of 61,016 holes. A length changes by 0.3 and 2.6 percent on the flat piece (median and 99 of 100 triangles).
- Where both sets have the same sheet on the same scan the normals differ by 2.5 and 5.3 degrees (median and 90 of 100, 1,042,012 vertices of ATLAS-30K).
- The shortest ways in one crop agree with an exact method (Mitchell, Mount and Papadimitriou, pygeodesic) within 0.2 percent on 98 of 100 pairs (2,364 pairs). The ways between two crops agree with it within 0.6 percent on 90 of 100 pairs in the seven flat blocks and within 5.5 in PHercParis4, counted where the line crosses no hole. This is about the length and does not say that both ends lie on one sheet, [which often fails](#where-it-fails).
- 693 pairs of ATLAS-30K have both centres on one of the large pieces of PHercParis4. The way here is 0.996 times theirs (median, and 90 of 100 lie in 0.96 to 1.01).

## What did not work

- Taking the votes across the sheets as exact numbers. In pressed papyrus the model leaves sheets out, and every one it did not see pulled the numbers together over whole areas. Now a vote across the sheets only says that there is at least one more.
- Counting twice. Every block of 32 papyri was counted two times, and 341 of 12,132 crops were taken out because the two counts gave different labels. Before that they contradicted each other on 0.01 of 100 pairs. But both counts stand on the same votes, so they make the same jumps.
- Weighing the papyrus between two sheets. If it does not weigh one sheet the space gets code 3. That finds places where a sheet is missing, and still the piece in PHerc0814 went through.
- Training windows with the space between two sheets as background. The small net kept fewer touching sheets apart than with no answer there. [EXAM.md](EXAM.md#ways-to-make-training-windows) has all five ways I tried.

## ATLAS-30K

[ATLAS-30K](https://huggingface.co/datasets/Qualzz20/ATLAS-30K) by Qual was the reason to try this. It holds 29,359 patches of sheet from 36 papyri, each one a connected piece with normals and flat coordinates, and the large fibres traced on them, which this set has not. 34 of the papyri are in both. A patch there follows one sheet over a longer way, a crop here says how the sheets lie beside each other, so the two go well together. The blocks of 32 papyri were put where it has many patches, its surfaces helped to test these labels, and the small net here is Qual's atlas-mini-h. Many thanks for all of it.

## Try it

160 crops, 4 of every papyrus, with every program, the exam and the net, in 32 MB. Python 3.12 or newer:

```
curl -LO https://github.com/AndreasHad04/kollema/releases/latest/download/kollema_sample.zip
unzip kollema_sample.zip && cd kollema_sample && pip install -r requirements.txt
python windows.py labels my_windows --each 2
python exam.py --windows 16
```

The third line makes 78 training windows and reads the scan for them from the public bucket. That takes some minutes, and when it is started again it goes on where it stopped. The fourth is the [exam](EXAM.md) without a model, that is chance.

With a CUDA card: set up [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) beside this folder as its README says, in the same Python, and come back.

```
export PYTHONPATH=$PWD/../atlas-mini-h:$PWD/../atlas-mini-h/villa/dinovol
python exam.py small_net.py --windows 16
python train.py my_windows my_net.safetensors --steps 400
NET=my_net.safetensors python exam.py small_net.py --windows 16 --name my_net
```

These are the exam for the net of this release, a short training on those 78 windows, and the exam for the net that comes out of it. [EXAM.md](EXAM.md#what-should-come-out) says what should come out.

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

The first writes the meshes of a part as npz files. The second writes its trusted sheets as tables with the columns, types and meanings of ATLAS-30K, so that programs written for that set read them too (needs `pip install pyarrow`). The third writes a folder a sheet that VC3D opens.

```
python windows.py labels my_windows --n 2000
python pairs.py labels pairs.csv.gz
python exam.py my_model.py
```

The first line makes windows of 128 voxels for train.py and for the trainer of atlas-mini-h, the second draws the table of pairs again from the labels, the third is the exam for your model. For the whole set clone this repository and unpack the archives beside the programs, each one brings its part of `labels/`. The folder of the sample has a crops.csv of its own with its 160 crops, so the archives do not belong there.

In pairs.csv.gz `kind` is `near` for two points in one crop and `far` for two crops (do not use the far ones yet, see [above](#where-it-fails)). `apart` is 0 for two points on one sheet and 1 for two sheets that touch. `straight_voxels` is the straight line between them, `along_voxels` and `along_mm` the way along the sheet. For two points in one crop that is the shortest way over the mesh, round its holes. For two crops (seven flat blocks and PHercParis4) it is the length of the line on the large flat sheet that both lie on, across its holes (pieces.npz holds the measure of these sheets).

`my_model.py` needs one function `predict(scan)`, [EXAM.md](EXAM.md) has the rest.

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
| EXAM.md | what the exam asks, what it cannot see, what should come out |
| ANCESTRY.md, prove_reserved.py, blocks.csv, reserved.csv, small_net_windows.csv | where every label comes from, and the proof for the reserved thirds |
| small_net.safetensors, small_net.py | atlas-mini-h trained on this set |

`crops.csv` names every crop with its scan, its place, its split (train, val, test) and how much of it is trusted. PHerc1756p is the test part, one block of 1,024 voxels in ten is val. Its columns `sheets` and `touching` count what passes through the crop. A label file holds a few sheets more, up to 32 voxels outside, because the phase at the border needs them.

## Where it comes from

- Labels, tables, code and the net: MIT, copyright Andreas Hadjinicolaou. LICENSE names the files that stand under another licence.
- The scans are not in here. The loader reads them from the public bucket. They keep their own licence (CC BY-NC 4.0, Vesuvius Challenge and EduceLab), and so do the pictures above, because they show scan data.
- The first labels come from winding surface model v3 (scrollprize, Hugging Face). Its page states no licence.
- The small net is [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) (Qualzz, MIT) with a decoder trained on this set, and the file here holds that decoder alone. Its backbone is DINOvol of the Vesuvius Challenge, read from [Hugging Face](https://huggingface.co/scrollprize/g256_compassrope_qknorm_step_781000) and checked by its hash. That page states no licence.
- The exam stands on surfaces that Qual and the organisers published, [EXAM.md](EXAM.md#where-the-points-come-from) names them.
- The labels were tested with ATLAS-30K, with surfaces of PHerc1756p and cass94snumero by Qual, of six flat blocks by Forrest, and with the published wraps of PHercParis4. [ANCESTRY.md](ANCESTRY.md) lists every source with its licence and where that licence is written.
