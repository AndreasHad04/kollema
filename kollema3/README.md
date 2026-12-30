# KOLLEMA 3: 1,073 cubes of 512 voxels with numbered sheets

These cubes are cut out of the public scans of Herculaneum papyri. The sheets in them are numbered, and a mask says where they aren't. I put the answers of winding surface model v3 together into one count for each cube and marked the steps where it isn't sure. There are faults in it, the ones I know are listed.

973 of the cubes are new, from 32 papyri. The other hundred are [KOLLEMA 2](https://github.com/AndreasHad04/kollema/releases/tag/v2.0), unchanged. The new ones were made from half as many readings of v3 and are a little worse ([NOTES3.md](NOTES3.md) has both).

You can scroll through 132 of the cubes in your browser: https://andreashad04.github.io/kollema/

The cubes are [on Hugging Face](https://huggingface.co/datasets/andreashad/kollema-windings) too, with seven whole scrolls to cut more from and a winding model I trained further.

## How good are the numbers?

New cubes only. What was checked was picked at random. A step goes from one sheet to the next. Sheets without a doubtful step between them are a pack. A line is the middle of a sheet in a section of the scan.

| question | result |
|---|---|
| How many steps are marked as doubtful? | 31.6%, 10,221 of the 32,368 steps where both sheets have a file |
| How often is a marked step really wrong? | in the first hundred a second count said something else at 20 of 178 (11%) |
| How much of the numbered papyrus is in the largest pack of its cube? | 33.1% |
| I counted the same papyrus again from another cube. How often do the two counts disagree inside a pack? | 38 of 1,769 steps, at most 2.8% |
| The team has traced many fibres, and each of them stays in its sheet. How often does the number change along one? | 26 times on 164 cm in 49 cubes of two papyri, 18 of them at a marked step |
| Brilliant Nodes counted some of these sheets from other maps. How often do we agree inside a pack? | 1,382 of 1,414 |
| I numbered three of these scrolls from end to end too, and 50 of the cubes can be laid against that. How often do two places one to three sheets apart get another distance? | 8.9% in the middle cube, under 1% in eight, over 20% in eight. Where a traced fibre could tell which count was wrong, it was this one 8 times and the other one 11 times |
| How often does a line jump to another sheet? | about 30 times on 1,310.7 cm of lines in 30 cubes (estimated, 10 to 55). Judged on enlarged pictures of the scan, line by line |
| How often was a sheet passed over? | at 7 of 240 places, 4 more can't be told. Judged on the same pictures |
| What share of the papyrus is numbered? | 77.4% |

"At most" is the 95% limit. All lines were checked twice, and the two passes missed 8 and 5 of 28 jumps that I had put in. From one pack to the next the count may be off by one sheet or more (along the traced fibres by one 11 times, by two 6 times, by three once), so treat every pack as a count of its own. The faults I know are in `known_places.csv` and `fibre_changes.csv`. `whole_count.csv` has the 554 places where my count of the whole scroll says something else, so look there first.

**Weak cubes.** Eight have a number on less than 35% of their papyrus: the six of PHerc. MAN. 5, one of MAN. B and one of 175B. 48 cubes of PHerc. 841, 358 and 846B reach into the outer pass of their scan, which sits a little beside its place. `cubes.csv` names them (`weak`, `outer_pass`).

## What are they good for?

They're a start for labels by hand, or something to hold against another count. They can't show whether v3 is right, they come from its answers.

For training I can't show a gain. After more training on 90 of the first hundred v3 gave 87.6% and 88.9% right answers along traced fibres, against 87.7% and 88.8% before. `split` in `cubes.csv` keeps four papyri apart as a test.

What did help is the fibres the team traced by hand. The winding model on Hugging Face learned from those.

## Get the cubes

```
# Python 3.11 or newer
git clone --depth 1 https://github.com/AndreasHad04/kollema
cd kollema/kollema3
pip install numpy zarr
python get.py PHerc0332_z07488_y02304_x02304   # one cube, 11 MB, done in a few seconds
python get.py --papyrus PHerc0211              # 33 cubes, 324 MB
python get.py --hard                           # cubes from the hardest places, 4.4 GB
python get.py --all                            # 9.3 GB, 56 GB when unpacked
```

It checks every archive and writes each cube as zarr.

```python
import cubes
c = cubes.load('cubes/PHerc0332_z07488_y02304_x02304.zarr', scan=False)
c['winding']   # number of the sheet, whole on its line. 7.4 is four tenths of the way from sheet 7 to 8
c['mask']      # 0, or why the papyrus was left out
c['pack']      # 1 is the largest pack, 0 is none
```

`cubes.load` can also bring the piece of the scan (`pip install fsspec aiohttp`). **A cube starts 32 voxels after the place in its name, on all three axes.** `origins.csv` has the start of every cube.

**Label volumes:** `python cubes.py labels cubes/NAME.zarr` prints the command for villa's `voxelize_objs` and writes the small file it needs. Every sheet gets its own label. Two cubes took 22 and 56 seconds on my laptop.

## Correcting one

`fix_here/NAME.csv` has the most doubtful steps first, then steps close to the limit, then papyrus without a number. For 81% of these steps a row gives a spot where the two sheets lie side by side, both files, and where between them the count is least sure. In VC3D open the scan as a project, then File, Stores, Import from Folder, and pick `sheets/NAME`. `cubes.shift` moves the numbers behind a corrected step, NOTES3.md has an example. Corrected cubes are welcome, just open an issue.

## Where the cubes come from

The places were picked at random before the first one was read, 96 of them from the hardest third of my list. 40 cubes were left out because of a fault in their files, `places.csv` names it. No cube is in the top third that the 3D ink prize keeps back (`prove_reserved.py`).

The files of this release won't be replaced.

## Thanks

To the Vesuvius Challenge team and the annotators for the scans, the winding model and the traced fibres, and to Brilliant Nodes for sheetstack. Numbers, sheets, tables and code are MIT, copyright Andreas Hadjinicolaou. The scans and the pictures of them in the archives stay CC BY-NC 4.0.
