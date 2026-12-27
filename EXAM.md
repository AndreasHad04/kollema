# The exam

A small tool that asks a surface model one question: does it keep two touching sheets apart while one sheet still hangs together? It is my own test, written beside this set, and it asks for the one thing this set was made for. It says nothing about how well a model finds a sheet, how clean its surface is or how useful it is for anything else.

## How it works

`my_model.py` has one function `predict(scan)`. It gets a crop of the scan (uint8, 128 voxels a side, axes z y x) and gives back an array of the same shape, high on the sheet.

```
python exam.py my_model.py                 all 160 windows of each of three papyri
python exam.py my_model.py --pad 32        predict gets 192 voxels a side, the middle 128 count
python exam.py                             no model, the grey of the scan itself
```

1. In every window lie pairs of points on surfaces that other people made: two points on one sheet, or two points on two sheets that touch.
2. The answer of the model is cut at a level. A pair hangs together when both points lie in one connected piece.
3. The level is set so that 90% of the pairs on one sheet still hang together. The result is the share of pairs on two sheets that are apart at that level.

The surfaces run through the air in places. A pair counts only when the scan shows papyrus at both of its points: the scan is smoothed, its level between air and papyrus is Otsu's threshold over the 160 windows of a papyrus, and within 2.5 voxels of both points something has to be brighter than that. On PHerc1756p, PHerc0139 and PHerc0172 4, 13 and 29% of the pairs on one sheet fall out, 9,189, 8,316 and 6,858 of 9,600 are left. `python exam.py --check-pairs` finds them again from the scan, `--all-pairs` counts all.

## What it cannot see

- Three papyri with 160 windows each, no more.
- The pairs lie where somebody could already follow the sheets. The places where nobody has a surface are not asked, and those are the hard ones.
- The surfaces have faults of their own, and a model that is right there loses points. On PHerc1756p the places where winding surface model v3 sees a surface change to the next sheet are left out.
- It does not see a sheet that is missing, a sheet that is not there, a surface beside the middle of its sheet, or a number that jumps outside one window.
- It leans towards nets that learned from this set. Six of the papyri the net of this release learned from were scanned in the same way as PHerc1756p, and the way the training windows are made was picked with this exam.

## What should come out

Numbers to check an installation with, from the grey of the scan to the model that the labels come from. Of 100 pairs on two touching sheets so many are apart:

| of 100 touching pairs, apart | PHerc1756p | PHerc0139 | PHerc0172 | all pairs: PHerc1756p | PHerc0139 | PHerc0172 |
|---|---:|---:|---:|---:|---:|---:|
| small net trained on version 1.2, 3,000 steps | 80.8 | 67.5 | 48.9 | 78.8 | 51.9 | 26.1 |
| the net of this release, the first of these three | 81.7 | 68.7 | 47.7 | 79.4 | 52.6 | 25.9 |
| the grey of the scan itself, no model | 10.5 | 12.8 | 10.3 | 10.0 | 11.1 | 9.2 |
| version 1.1, small net, 3,000 steps | 81.2 | 68.8 | 50.3 | 79.3 | 55.4 | 31.4 |
| version 1.1, the net of that release, 12,000 steps | 85.3 | 67.7 | 49.6 | 83.3 | 54.9 | 34.8 |
| winding surface model v3, source of the labels | 96.5 | 84.4 | 75.9 | 95.8 | 75.5 | 55.4 |

`python exam.py my_model.py --others` prints them below yours. The first line is the mean of three runs, which differ by 3.0 points at most. The small net learned from labels that a far bigger model made, so these numbers say what the small net took over from that model and nothing about the data of other people.

In version 1.1 windows.py gave an answer at every sheet and did not look at code 4, now it does. On the same places, with the same trainer and the same seed, the old answers give 80.9, 68.5 and 49.2, the new ones 81.7, 68.7 and 47.7. The exam lies where somebody could already follow the sheets, so this says what it costs to leave places out, and not whether the net makes fewer jumps.

The example in the [README](README.md#try-it) uses 16 windows. 400 steps take 118 seconds on an RTX PRO 6000. After them the net keeps 61, 36 and 39% of the touching pairs apart (PHerc1756p, PHerc0139, PHerc0172). A second run, installed fresh from the public files, took 119 seconds and gave 58, 33 and 31, so a few points more or less do not mean that something is wrong. 16 windows are few as well: small_net.safetensors reads 80, 47 and 47 on them and 81.7, 68.7 and 47.7 on all 160.

## Ways to make training windows

Five ways to make windows from these labels, tried on version 1.1 with the same small net and 3,000 steps, pairs with both points on papyrus. The first one is what windows.py did there. Since version 1.2 it also leaves out what is not trusted.

| training windows | PHerc1756p | PHerc0139 | PHerc0172 | runs |
|---|---:|---:|---:|---:|
| only what lies near a labelled sheet, or is dark, has an answer | 81.2 | 68.8 | 50.3 | 3 |
| the same places, only as many labelled sheets as a window with single patches has | 77.3 | 64.1 | 47.3 | 1 |
| the same places, the space between two sheets as background | 77.1 | 63.1 | 44.9 | 3 |
| the space between two sheets as background, as many windows from every papyrus | 74.4 | 61.2 | 45.3 | 3 |
| the same, only the 32 papyri with blocks of 768 voxels, labels of the first count | 72.0 | 61.7 | 44.7 | 3 |

## Where the points come from

- The points of the exam on PHerc1756p lie on surfaces that Qual published ([sandwich-v5](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/), no licence stated), fitted on the predictions of Qual's own net. This repository holds none of their coordinates. Where winding surface model v3 sees one of these surfaces change to the next sheet, 24 voxels on both sides are left out. 76% of the points also lie within 2.5 voxels of the surfaces that Forrest published there, which are not in this release.
- The points on PHerc0139 and PHerc0172 lie on the published wraps of the organisers and stand under the licence of that data, CC BY-NC 4.0.
- For PHerc1756p the exam holds no coordinates, only the numbers of the nodes, and reads the 156 files of Qual from their public address, once (119 MB). If that address does not answer, the exam says so and goes on with the other two papyri.
