# KOLLEMA

Herculaneum papyri with their sheets numbered, to train winding and surface models.

**[KOLLEMA 3.2 is on Hugging Face](https://huggingface.co/datasets/andreashad/kollema-windings)**, and that's the one to take:

- winding model v4 after more training on the sheet counts and fibres the Vesuvius Challenge team marked by hand. At heights it never saw, two places on one sheet get different numbers in 9.7% of the pairs with v4 and in 5.3% with this net. In 28 whole cubes of PHerc. 1667, a scroll it never learned from, 17.4% of the places have a wrong number with v4 and 11.1% with this net, and most of that comes from three of the cubes.
- a way to put the crops of a winding net together sheet by sheet, without training. In 28 cubes of PHerc. 1667 the wrong numbers of v4 go from 17.2% to 9.6% with it
- one command that numbers the sheets anywhere in a scan, `python kollema.py count`
- 141 cubes of 512 voxels and 300 of 256 out of seven scrolls with a number on every sheet. In the best 119 of them 1,409 of 1,441 counts made by hand are right.
- up to 198 joints in five scrolls, where one sheet of papyrus is glued to the next
- 950 places where a traced line may go over to another sheet, to look at before you train on them
- the traced fibres it learned from, 125 m in 55,323 pieces, and 1,203 places where one sheet goes on and the count of v3 changes
- 1,073 random cubes of 512 voxels from 32 papyri with numbered sheets, [132 of them to scroll through in the browser](https://andreashad04.github.io/kollema/)
- seven scrolls I unrolled, 24,186 cm² of numbered sheets

In this repository:

| | what it is |
|---|---|
| [kollema3/](kollema3/README.md) | 973 of the cubes, from 32 papyri |
| [kollema2/](kollema2/README.md) | the other 100 cubes, from 29 papyri |
| [the rest of this page](#kollema-1-58228-crops-of-192-voxels) | the first KOLLEMA, 58,228 crops of 192 voxels from 40 papyri |

## KOLLEMA 1: 58,228 crops of 192 voxels

An experiment in numbering every sheet of 40 Herculaneum papyri, to train surface models. There are errors in it.

**How many errors?** 30 random crops were checked line by line. In version 1.1 at least 19 of them have a line that jumps onto the next sheet, and in 15 it lies in a place that the label called trusted. Version 1.2 has a [check](#the-check) that marks such places as not sure. After it 6 of the same 30 crops still have a jump in a trusted place. Of 30 new crops, from the part where the check marks least, 4 have one. In 6 of the 30 new ones a label also cuts straight across the foot of a fold, and the check does not look for that.

![Three crops of this set, the scan beside the labels, with the jumps circled](images/hero.jpg)

*Three random crops, as they were in version 1.1, left the scan, right the labels. A colour is a sheet number, the space between two sheets is tinted where the label is trusted. Every one of the three has places where a number leaves its sheet. They are circled.*

### Why

Where papyrus is pressed, a surface model often draws two touching sheets as one, because its labels never say which sheet lies beside which. I wanted to know whether every sheet in a crop can be numbered well enough to train on it. (A kollema was one sheet of papyrus, glued to the next one to make a roll.)

### What I tried

1. Winding surface model v3 of the Vesuvius Challenge reads the scan in overlapping crops. Inside one crop it says how many sheets lie between two places.
2. Every crop votes. Votes along a sheet say "one sheet", votes across say "the next one or a later one". One number a place is found for a whole block at once, so that as few votes as possible are broken. In five of the seven flat blocks a small net of mine votes too, on pairs of points across a hole. It learned from surfaces that Forrest published of three of them and never voted in a block it had learned from.
3. Surfaces are drawn where the number is whole. Where a surface steps from one sheet to the next it is cut, and pieces that go on at the same height are put together. Then the sheets of a crop are numbered in their order.
4. The papyrus between two neighbours is weighed in the scan. If it does not weigh one sheet, there may be a sheet that nobody saw, and the space gets code 3.
5. New in version 1.2: a [check](#the-check) that does not know the model looks for places where a line may jump. They get code 4.

[ANCESTRY.md](ANCESTRY.md) says for every part which scan and which model it comes from and what is left of other people's work. The program that finds the numbers is not part of this release.

### What came out

For the most part the lines follow the sheets. But numbers still jump onto the next sheet, see [below](#where-it-fails).

- 58,228 crops of 192 voxels (8.14 to 9.60 um a voxel) from 40 papyri (parts A and B of one papyrus counted apart), 15,524 cm2 of sheet with a trusted space beside it (17,901 in version 1.1, before the check).
- In a crop every sheet that could be followed is drawn and has a number, 18 sheets pass through a crop on average. The number tells which sheet comes next.
- Between two neighbours the label is a phase that rises from 0 on one sheet to 1 on the next. 622,506 of these spaces are thinner than 20 voxels.
- Every sheet is a mesh too, 1,045,152 of them with normals and flat coordinates. One command makes them from the labels on your machine, so there is nothing more to download.
- Where there is no answer the label says so, and why.
- Every sheet has a score, the share of it that the check marks, once by the heights and once by the layers in the scan.
- A table of 5,956,787 pairs of points: 2,329,120 on two sheets that touch, 3,627,667 on one sheet with the way along it. Every way runs through trusted places only. 1,789,941 of them go from one crop into another. The ways are short, so they say nothing about a sheet over centimetres: over two crops half of them are under 129 voxels long and 95% under 356, inside one crop under 74 and 142.
- A small exam for surface models that asks how often two touching sheets are joined. It is my own test, [EXAM.md](EXAM.md) says how it works and what it cannot see.

![One crop of every papyrus](images/wall.jpg)

*One crop of every papyrus, picked at random from the better half of its crops, so the average looks worse. The figure behind the name is the number of sheets in the slice.*

### Where it fails

- Numbers jump onto the next sheet where the layers are pressed or fan out. In PHerc1218 the short pink end lies on another sheet, and the yellow piece near the bottom lies on the sheet that is blue next to it. In PHerc0814 a yellow piece lies one sheet too high. In PHerc0306B the yellow line steps over at the kink.
- In 1.1 three of the circled places counted as trusted: the pink end, the piece that lies too high and the kink. In this version the first two have code 4. The kink still counts as trusted.
- The check does not catch all of them. After it 6 of 30 crops and 4 of 30 new ones still have a clear jump in a trusted place, often a line that slides across a dark gap.
- It marks places that are fine, too. About 19% of the marks are false alarms, and 35% cannot be told.
- Where a sheet makes a fold, a bulge or a narrow wave the label often goes straight across its foot. The number stays right, but the surface does not lie on the sheet there. 6 of the 30 new crops have 11 such places together, and they count as trusted.
- The labels come through one model. Where v3 sees one sheet instead of two everywhere, the label does too.
- PHercParis4 is the weakest part.

So it is something to pretrain on or to mix with cleaner labels, not ground truth. If you see a bad place, an issue with the name of the crop helps.

### The check

A line that goes over to the next sheet does it at once, often behind a hole, or slowly, over 20 to 50 voxels. The check asks two things that know nothing of the winding model:

1. The heights alone. The line before a place and the line after it are drawn on to its middle. If they miss each other by more than 0.6 of a sheet within 8 voxels, or across a hole of up to 48, the place is marked. So is a place where two sheets come closer than a quarter of a sheet or change their order.
2. The layers in the scan. Every 4 voxels the check looks for the slope at which the scan adds up best along the sheet. All these slopes together give a surface that follows the layers over the whole crop, and the sheet is compared with it. If the sheet lies half a sheet higher or lower after a place than before it, the place is marked.

What lies within 6 voxels of a marked place gets code 4, if it had code 1. That is 20% of the places that were trusted in 1.1.

**How the jumps were counted.** Two slices through the middle of each of 30 crops, the scan beside the lines, the codes hidden. Every line was followed from one side to the other, and every place where it leaves its sheet was written down. That list was closed before the check ran on these crops. The check was tuned on 60 others, with jumps that were built in on purpose.

| found by the check | of 56 clear jumps | of the 31 in trusted places |
|---|---:|---:|
| a number that moves by a sheet within a few voxels, my first idea | 25 | 15 |
| with the order of the sheets and the layers in the scan | 46 | 23 |

**What its marks are worth.** In those slices it marked 282 places. All of them were checked once more, mixed with known jumps and with places where nothing had been marked, and without a hint which was which. 94 are jumps, 40 of which the first round had missed. 53 are none. 37 are lines that run through the air or along an edge. 98 cannot be told, most of them in pressed papyrus where no layer can be seen. So code 4 means not sure. It does not mean wrong.

**What it misses.** 10 of the 56. Of these lines five cross a dark gap or run through the air to another layer, three run onto the layer of their neighbour, and two are short pieces that lie on another sheet than the line before them.

![A crop where the check finds one of two jumps](images/check.jpg)

*White rings are jumps that were marked before the check ran, orange rings are the marks of the check. The light blue line crosses the dark gap in the middle and the check says nothing.*

**The part where it marks least.** In 6,908 crops from 32 papyri the check, set twice as sharp (a quarter of a sheet), marks less than a quarter of the trusted places. 5,396 of them are from PHercParis4. crops.csv has `core` 1 for them, and there code 4 goes by the sharper setting. 30 of them were picked at random, none of the crops from before, and checked twice with the codes hidden, the second time with a written rule for what counts as a jump. 11 have a clear jump. In 8 it lay in a trusted place of version 1.1, in 4 it still does. That is not fewer than in the whole set as far as 30 crops can show, so do not read `core` as clean. A separate pass over one slice of 12 of these 30 crops, without the first marks, found the same two jumps there and no other.

Every place that was marked in the 60 crops is in counted.csv, with the crop, the slice, the number and what it was taken for. If you see it differently, please say so.

**A second judge.** The surfaces of other people know nothing of this check. Two points on one of their sheets carried two numbers in 1.03% of the pairs in version 1.1. In the places that are still trusted it is 0.81, and 85% of the pairs are left.

### How I measured

On 39 of the 40 papyri I held the labels against surfaces that other people published. Two points on one of their sheets should carry one number here, two points on two of their sheets that touch should carry two. The table counts how often that is not so, in trusted places. These numbers sound better than the labels are: where nobody had a surface nothing was counted, and those are often the places that are hardest to follow. They also count pairs, not crops, so a jump at the end of a sheet hardly shows. The third column is version 1.1, before the check.

| part | checked with | one sheet of theirs, two numbers here, % of pairs, version 1.1 | version 1.2 | two sheets of theirs, one number here, % of pairs, version 1.2 |
|---|---|---:|---:|---:|
| 32 papyri | ATLAS-30K (Qual) | 0.26 | 0.14 | 0.01 |
| PHerc0525 | Forrest | 0.90 | 0.70 | 0.42 |
| PHerc0608p | no surfaces of others known to me. v3, asked along the sheets, sees a change of sheet within 24 voxels on 5.1 percent of the surface (code 4) | | | |
| PHerc1482p | Forrest | 1.21 | 0.82 | 0.69 |
| PHerc1585p | Forrest | 1.12 | 0.54 | 0.62 |
| PHerc1592p | Forrest | 0.79 | 0.53 | 0.56 |
| PHerc1756p | Forrest, Qual | 1.31 | 1.03 | 0.62 |
| cass94snumero | Forrest, Qual | 0.90 | 0.73 | 0.41 |
| PHercParis4 | published wraps | 3.19 | 2.73 | 0.58 |

The 32 papyri one by one stand in [ANCESTRY.md](ANCESTRY.md), from 0.00% (PHerc0490B) to 0.36% (PHerc0257) of the pairs on one sheet.

- These surfaces have mistakes of their own, so the shares are the faults of both sides together.
- A number holds inside a crop. In the next crop the same sheet can have another number. In PHercParis4 the numbers are the turns of the scroll.
- PHercParis4 is the weakest part. Of the 52,138 crops that surfaces of others cross, 3,282 have more than 5% of the pairs numbered otherwise (4,053 of 52,684 before the check), and 2,893 of those lie in PHercParis4.
- The highest third of the 13 scrolls that the 3D ink prize keeps back is not touched, not by a label, not by what v3 read for the count, not by the net. `python prove_reserved.py labels` shows it from the files.

Pairs of points on one sheet, held against the same surfaces, wherever one of them passes within 3 voxels of both points. The table has the share of these pairs that lie on two layers there, in percent:

| part | surfaces of | both points in one crop | the way goes over two crops |
|---|---|---:|---:|
| 32 papyri | ATLAS-30K (Qual) | 0.57 | 0.60 |
| PHerc0525 | Forrest | 0.22 | 0.32 |
| PHerc1482p | Forrest | 0.15 | 0.24 |
| PHerc1585p | Forrest | 0.19 | 0.28 |
| PHerc1592p | Forrest | 0.15 | 0.15 |
| PHerc1756p | Forrest | 0.34 | 0.51 |
| PHerc1756p | Qual | 2.17 | 2.85 |
| PHercParis4 | published wraps | 2.75 | 3.26 |
| cass94snumero | Forrest | 0.38 | 0.55 |
| cass94snumero | Qual | 0.13 | 0.09 |

- On the 32 papyri 22% of the pairs over two crops and 8% inside one crop cannot be told, because the patches end between the points. For PHerc0608p there is nobody to ask.
- For 20 random pairs over two crops the papyrus was followed in the scan from one point to the other. 12 stay on their layer, 0 change it, and for 8 there is no telling, because the papyrus is pressed or torn there.
- Pairs on two sheets lie on two layers in 99.97% of the cases or more, in every part that somebody has surfaces of.

Meshes and ways, checked on crops picked at random, 1,587 of them for the meshes:

- The vertices lie where number plus phase is whole, to 0.01 voxels in 99%. The normals differ from the gradient of number plus phase by 1.4 and 3.3 degrees (median and 90%).
- None of 304,734,378 triangles is turned over on the flat piece, and no face lies over one of 61,016 holes. A length changes by 0.3 and 2.6 percent on the flat piece (median and 99% of the triangles).
- Where both sets have the same sheet on the same scan the normals differ by 2.5 and 5.3 degrees (median and 90 of 100, 1,042,012 vertices of ATLAS-30K).
- A way in the table of pairs goes straight ahead over the sheet. On 2,638 pairs inside one crop, from 80 crops picked at random, its length differs from the shortest way over the mesh by 0.7 percent at most in 90% of the pairs. Those shortest ways agree with an exact method (Mitchell, Mount and Papadimitriou, pygeodesic) within 0.2 percent on 98% of the pairs (2,364 pairs).

### What did not work

- Taking the votes across the sheets as exact numbers. In pressed papyrus the model leaves sheets out, and every one it did not see pulled the numbers together over whole areas. Now a vote across the sheets only says that there is at least one more.
- Counting twice. Every block of 32 papyri was counted two times, and 341 of 12,132 crops were taken out because the two counts gave different labels. Before that they contradicted each other on 0.01% of the pairs. But both counts stand on the same votes, so they make the same jumps.
- Weighing the papyrus between two sheets. If it does not weigh one sheet the space gets code 3. That finds places where a sheet is missing, and still the piece in PHerc0814 went through.
- Pairs of points over several crops, drawn from one large sheet laid flat. Version 1.1 had 8,246,503 of them. The length of the ways had been tested, but not whether both ends lie on one sheet, and by the surfaces of others between 2 and 16% do not, depending on the block and on whose surfaces are asked, because a large sheet changes its layer on the way. The tables that meshes.py writes for programs of ATLAS-30K named patches on such a large sheet as one group, with distances. Now a way ends where the label is not trusted, both ends are tested, and the tables have no groups.
- Three other signs of a jump. A step across the layers within 8 voxels found 17 of the 56 clear jumps, an angle of over 45 degrees between sheet and layers 19, and fibres that end 7, while they fire all over the crop.
- Training windows that ignore the codes. In 1.1 the loader (windows.py) gave an answer at every sheet and did not look at code 4, now it does.
- Training windows with the space between two sheets as background. The small net kept fewer touching sheets apart than with no answer there. [EXAM.md](EXAM.md#ways-to-make-training-windows) has all five ways I tried.

### ATLAS-30K

[ATLAS-30K](https://huggingface.co/datasets/Qualzz20/ATLAS-30K) by Qual was the reason to try this. It holds 29,359 patches of sheet from 36 papyri, each one a connected piece with normals and flat coordinates, and the large fibres traced on them, which this set has not. 34 of the papyri are in both. A patch there follows one sheet over a longer way, a crop here says how the sheets lie beside each other, so the two go well together. The blocks of 32 papyri were put where it has many patches, its surfaces helped to test these labels, and the small net here is Qual's atlas-mini-h. Many thanks for all of it.

### Try it

160 crops, 4 of every papyrus, with every program, the exam and the net, in 29 MB. Python 3.12 or newer:

```
curl -LO https://github.com/AndreasHad04/kollema/releases/download/v1.2/kollema_sample.zip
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

### Use

`pip install -r requirements.txt` with Python 3.12 or newer. The labels alone need only numpy.

```python
import sheets
q = sheets.labels("labels/PHerc0125/PHerc0125_z10752_y04800_x05184.npz")
q["phase"], q["number"], q["code"]                          # three arrays of 192 x 192 x 192, axes z y x
ct = sheets.scan("PHerc0125", (10752, 4800, 5184))          # the same crop of the public scan
```

`code` is 1 where the label is trusted, 2 where two numbers contradict each other, 3 where the papyrus between two sheets does not weigh one sheet, 4 where the surface may change from one sheet to the next (that is where the check stands), 5 where the surface is as smooth as a sample holder, 0 where there is no answer.

`sheets.heights(file)` gives the sheets themselves, and in the second thing it returns `q["score"]` holds the two scores of every sheet.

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

The first line makes windows of 128 voxels for train.py and for the trainer of atlas-mini-h. A sheet has an answer there only where the label is trusted on one side of it (`--doubt`: everywhere, as in version 1.1). The second draws the table of pairs again from the labels, which takes a while, the third is the exam for your model. For the whole set clone this repository and unpack the archives beside the programs, each one brings its part of `labels/`. The folder of the sample has a crops.csv of its own with its 160 crops, so the archives do not belong there.

In pairs.csv.gz `kind` is `near` for two points in one crop and `far` for two crops. `apart` is 0 for two points on one sheet and 1 for two sheets that touch. `straight_voxels` is the straight line between them, `along_voxels` and `along_mm` the way along the sheet, 60 voxels or more. The way starts at a trusted place and goes straight ahead over the sheet, from crop to crop, until the label is not trusted, has a hole or ends. The second point is any place on it.

`my_model.py` needs one function `predict(scan)`, [EXAM.md](EXAM.md) has the rest.

| file | what it holds |
|---|---|
| kollema_sample.zip (29 MB) | 160 crops, 4 of every papyrus, with every program, the exam and the net |
| labels_*.zip (6.1 GB in 42 files) | one papyrus a file, PHercParis4 in 3, at most 1 GB each. To unpack beside the programs |
| pairs.csv.gz | 5,956,787 pairs of points |
| archives.csv, SHA256SUMS | content, size and hash of every download, the most useful first |
| crops.csv, volumes.csv | the crops, and the address of every scan |
| sheets.py, requirements.txt | the loader, 52 lines, and what it needs |
| windows.py, pairs.py | training windows and pairs from the labels |
| meshes.py | every sheet as a mesh, tables for programs of ATLAS-30K, folders for VC3D |
| exam.py, exam/ | the exam and its points |
| train.py | the training of the small net |
| counted.csv | every place that was marked in the 60 checked crops |
| CARD.md | the set on one page |
| EXAM.md | what the exam asks, what it cannot see, what should come out |
| ANCESTRY.md, prove_reserved.py, blocks.csv, reserved.csv, small_net_windows.csv | where every label comes from, and the proof for the reserved thirds |
| small_net.safetensors, small_net.py | atlas-mini-h trained on this set |

`crops.csv` names every crop with its scan, its place, its split (train, val, test) and how much of it is trusted. `core` is 1 for the crops where the check marks least, `checked_out` is the share of the trusted places of version 1.1 that it marks. PHerc1756p is the test part, one block of 1,024 voxels in ten is val. Its columns `sheets` and `touching` count what passes through the crop. A label file holds a few sheets more, up to 32 voxels outside, because the phase at the border needs them.

### Versions

- 1.2: the check, with code 4 where it marks a place that had code 1. The sheets, their numbers and their places are the same as in 1.1, so a label file of 1.1 differs only in its codes and has no score. The table of pairs is new, please do not use the `far` pairs of 1.1 any more. windows.py leaves out what is not trusted, `meshes.py --atlas` writes no groups and no distances over several crops, and the small net was trained again.
- 1.1: meshes, tables for programs of ATLAS-30K, folders for VC3D, the way along the sheet for every pair.

**What stays.** The files of version 1.2 are not changed and not replaced, and a crop keeps its name. New cubes come as sets of their own, like [KOLLEMA 2](kollema2/README.md).

**What it ran on.** RTX PRO 6000 cards, for the winding model and for the small net.

### Where it comes from

- Labels, tables, code and the net: MIT, copyright Andreas Hadjinicolaou. That covers the sheets that meshes.py makes, they are numbers and hold no grey value of the scan. In my sets of whole scrolls the meshes come together with pictures of the papyrus, and those sets are CC BY-NC 4.0 as a whole. LICENSE names the files that stand under another licence.
- The scans are not in here. The loader reads them from the public bucket. They keep their own licence (CC BY-NC 4.0, Vesuvius Challenge and EduceLab), and so do the pictures above, because they show scan data.
- The first labels come from winding surface model v3 (scrollprize, Hugging Face). Its page states no licence.
- The small net is [atlas-mini-h](https://github.com/Qualzz/atlas-mini-h) (Qualzz, MIT) with a decoder trained on this set, and the file here holds that decoder alone. Its backbone is DINOvol of the Vesuvius Challenge, read from [Hugging Face](https://huggingface.co/scrollprize/g256_compassrope_qknorm_step_781000) and checked by its hash. That page states no licence.
- The exam stands on surfaces that Qual and the organisers published, [EXAM.md](EXAM.md#where-the-points-come-from) names them.
- The labels were tested with ATLAS-30K, with surfaces of PHerc1756p and cass94snumero by Qual, of six flat blocks by Forrest, and with the published wraps of PHercParis4. [ANCESTRY.md](ANCESTRY.md) lists every source with its licence and where that licence is written.
