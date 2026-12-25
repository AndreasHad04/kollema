---
license: mit
pretty_name: KOLLEMA
task_categories:
- image-segmentation
tags:
- herculaneum
- vesuvius-challenge
- papyrus
- ct
- 3d
size_categories:
- 10K<n<100K
---

# KOLLEMA in one page

Numbered sheets of 40 Herculaneum papyri: 58,228 crops of 192 voxels, 15,524 cm2 of sheet with a trusted space beside it, an experiment, to train surface models. It is a first pass and there are errors in it. The long text is [README.md](README.md), the origin of every part stands in [ANCESTRY.md](ANCESTRY.md).

| | |
|---|---|
| one example | a cube of 192 voxels, 18 numbered sheets on average, the space between two neighbours as a phase from 0 to 1, a code that says where the label is trusted and why not elsewhere |
| training, validation, test | 50,904, 6,488 and 836 crops. PHerc1756p is the test part, of the others one block of 1,024 voxels in ten is validation |
| pairs of points | 5,956,787: 2,329,120 on two sheets that touch, 3,627,667 on one sheet with the way along it, 1,789,941 of them from one crop into another |
| meshes | 1,045,152, every sheet of every crop with normals and flat coordinates, made from the labels by meshes.py |
| voxel size | 8.14 to 9.60 um |
| download | 6.1 GB in 42 archives of at most 1 GB, a sample of 29 MB to try. archives.csv lists size and hash |
| scans | not in here, read from the public bucket by the loader |
| made by | a computer, from the scans and winding surface model v3. On 39 of the 40 papyri the labels were held against surfaces that other people published, the README has the numbers |

## Good for

- training and testing surface and winding models on scans of 8 to 10 um
- a loss on pairs of points: together on one sheet, apart on two that touch
- asking a surface model how often it joins two touching sheets (exam.py, my own test, [EXAM.md](EXAM.md) says what it cannot see)

## Not good for

- ground truth: the labels are computed, no sheet was traced. Pretrain on them or mix them with cleaner labels
- judging winding surface model v3, the labels come from it
- counting the turns of a scroll across crops: a number holds inside one crop (in PHercParis4 it is the turn)
- the highest third of the 13 scrolls of the 3D ink prize, it is not in here

## Known faults

- Numbers jump onto the next sheet where layers are pressed or fan out. Of 30 crops drawn by lot and gone through one by one at least 19 have a clear jump. A check marks places like that as not sure (code 4). After it 6 of the 30 still have a jump in a place with code 1, and so have 4 of 30 new crops from the part where the check marks least.
- Code 4 means not sure, not wrong: about a third of the marks are jumps, the rest are none or cannot be told.
- Where a sheet makes a fold or a narrow wave the label often goes straight across its foot. The check does not look for that.
- By the surfaces of others 1.7 of 100 pairs on one sheet over two crops lie on two layers, and 1.4 of 100 inside one crop. PHercParis4 is the weakest there too.
- Two points on one sheet of somebody else's surfaces get two numbers here in 0.00 to 2.73 of 100 pairs, by part. PHercParis4 is the weakest. The table by papyrus is in ANCESTRY.md.
- Where two sheets are pressed into one and v3 sees one, the label sees one too.

## Licence

Labels, tables, programs and the net: MIT, copyright Andreas Hadjinicolaou. The scans keep CC BY-NC 4.0 (Vesuvius Challenge and EduceLab). LICENSE names every file that stands under another licence.
