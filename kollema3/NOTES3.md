# Notes to KOLLEMA 3

## How the numbers were made

Winding surface model v3 of the Vesuvius Challenge was read eight times over each cube. A solver then looked for the one numbering of the whole cube that costs least, given those readings, the direction of the layers in the scan and the weight of the papyrus from one line to the next. Where one sheet more or one sheet less would have cost little, the step became a border between two packs, and its price says how little: a low price is a doubtful step. The steps one by one are in the [README of KOLLEMA 2](https://github.com/AndreasHad04/kollema/blob/main/kollema2/README.md#what-i-tried). The solver itself isn't published.

The solver doesn't get the strips of the papyrus. They have a say later, at three points. A sheet that the program puts in after the first count stays only if the strips don't object. A step where they object becomes a border whatever its price, that's so at 2,019 steps. And where the strips and the weight both say that the count stands, a cheap step is no border. 395 steps in 240 cubes have a price under 0.30 and are left alone for that reason (`lifted` in `borders.csv`). Where they can be read (54% of the numbers), and once the steps where they object are marked, the strips show one sheet for one number 18,058 of 18,169 times.

Most of what the solver knows comes from v3. So these cubes can't tell whether v3 itself is right, and a net that repeats v3 will score best in `score.py`.

## Beside the first hundred

KOLLEMA 3 is bigger and a little worse. Every measure that I have for both sets points the same way, though 68 of the first hundred cubes came from the hardest third of my list and only 96 of the new ones.

| | first hundred | new cubes |
|---|---|---|
| steps marked as doubtful | 978 of 3,331, 29.4% | 10,221 of 32,368, 31.6% |
| marked borders in a cube, also where a sheet has no file | 11.8 | 12.9 |
| largest pack, share of the numbered papyrus | 37.9% | 33.1% |
| papyrus with a number | 77.7% | 77.4% |
| steps where a second count disagrees, one cube alone | 13 of 814, 1.6% | 38 of 1,769, 2.1% |
| the same inside the packs of both cubes | 0 of 333 | 2 of 717 |
| sheets with the same number in both counts, packs lined up first | 629 of 630 | 1,305 of 1,315 |
| steps where the count of Brilliant Nodes agrees | 205 of 208, 98.6% | 1,382 of 1,414, 97.7% |
| places where a sheet was passed over | 5 of 320, 1.6% | 7 of 240, 2.9% |
| jumps on a metre of line, missed ones added | 1.8 | 2.3 |
| strips that show one sheet for one number | 2,177 of 2,179 | 18,058 of 18,169 |

A step counts here when it goes from one number to the next and both sheets have a file. The README of KOLLEMA 2 says 29.9%, that's over all numbers of its cubes, also those without a file. In the new cubes 2,333 more borders lie at steps where one of the two sheets or both have no file. They are in `borders.csv` as well, with `both_files` 0.

Each cube of the first hundred was read sixteen times and not eight. On ten of them, picked at random, the shorter way gave the same number at 301 of 301 steps inside packs and drew 82 of 90 borders again. In the first hundred some places were also mended after they had been looked at. In the new ones nothing was changed after the looks, so the faults counted in the README are the faults of the files you get. (376 borders say "the count was changed here". There the program itself put a sheet in or took one out after it had asked for the prices, long before any look.)

## The same papyrus, counted twice

40 of the new cubes were picked at random, and for each of them a second cube that shares half of its papyrus was read and solved from the start. One of these second cubes held too little papyrus, so 39 pairs are left. The rule and what it had to reach were fixed before the first of them was read.

- 1,305 of 1,315 sheets carry the same number in both counts, once the packs of the two cubes are lined up with each other. As they stand in the files it's only 69.7%, because from one pack to the next a count may be off.
- Inside the packs of both cubes the two counts disagree at 2 of 717 steps, so at most at 0.9%.
- With one cube alone you only know its own borders. There the other count says something else at 38 of 1,769 steps, at most 2.8%.

What a price is worth in these pairs, if you cut the packs yourself with `cubes.packs(path, limit)`:

| price under which a step is a border | steps without a border in both cubes | where the counts disagree |
|---|---|---|
| 0.05 | 1,122 | 40 |
| 0.10 | 1,067 | 34 |
| 0.15 | 979 | 23 |
| 0.20 | 868 | 8 |
| 0.25 | 791 | 4 |
| 0.30, as in the files | 717 | 2 |
| 0.40 | 599 | 1 |

"At most" is the 95% limit, as if every step had been drawn by itself. They come from 39 pairs, so the real limits are a bit wider.

Both counts of a pair come from the same solver and the same winding model, so a mistake that both make alike stays hidden here. The count of Brilliant Nodes, the rhythm of the strips and the weight of the papyrus don't come from that model.

## Along fibres traced by hand

The team has traced papyrus fibres. Each of them stays in its sheet, so the number along it has to stay the same. 49 of the new cubes lie on such fibres.

| on papyrus that has a number | PHerc. 332, 21 cubes | PHerc. MANB, 28 cubes |
|---|---|---|
| length of fibre | 108.0 cm | 56.1 cm |
| the number changes at a marked border | 16 times | 2 times |
| it changes inside a pack | 6 times | 2 times |

At the 18 changes at a marked border the number goes on by one 11 times, by two 6 times and by three once. So don't stop after one sheet when you correct such a step.

That is the rule of KOLLEMA 2: a change is 0.7 of a sheet or more against the last 40 voxels. A second rule asks for another level at least 0.95 of a sheet away that holds for 40 voxels, so it also finds slow drifts. It gives 10 and 10 changes on 111.9 cm of PHerc. 332, and 2 and 1 on 57.9 cm of PHerc. MANB. With the masked parts it's 31 changes on 238.4 cm by the first rule. In the first hundred cubes the same count gave 4 on 72.5 cm of PHerc. 139.

`fibre_changes.csv` lists the 26 places of the first rule. The changes inside a pack were checked once more on pictures of the scan. On PHerc. 332 the number is wrong at two of the six, they are in `known_places.csv`. At three the traced line leaves its sheet, and one can't be told. The two on PHerc. MANB can't be told either, the papyrus splits into strands there.

**Against the whole scrolls.** 58 cubes of PHerc. 332, PHerc. 1667 and PHerc. MAN. B lie in scans that I have numbered from end to end. Eight of them hold the core of the roll or too little papyrus with both numbers, 50 are left. Both counts were asked at random voxels. Inside a pack their difference has to stay the same, and `whole_count.csv` has every patch of more than about 6,700 voxels where it doesn't. The two counts came from the same model, so a fault of the model can stand in both. Along hand traced fibres 8 changes were in this count alone and 11 in the whole one alone, so neither is the judge of the other.

## How the lines and places were checked

The lines and places were judged on enlarged pictures of the scan.

**Lines.** 30 cubes were picked at random, with 1,310.7 cm of lines outside the masks. Every line was pulled straight out of the scan and followed twice from end to end. 28 jumps had been put in on purpose. One pass found 20 of them, the other 23, and five were missed by both. Besides those, the passes marked 590 places as a jump, a line in the air or a break. They agreed on 116 of them.

150 of these places were picked at random, 70 out of the 116 that both passes had marked, 45 out of the 287 that only the first round had marked and 35 out of the 187 that only the second had, and checked again in two directions, mixed with 30 places nobody had marked. The result was 8 jumps (5 of the 70, none of the 45, 3 of the 35), 20 places where a line leaves its sheet for a bit and comes back (`known_places.csv` has them), 101 without a fault, 14 where the fault lies inside the mask, and 7 that can't be told. For all 590 places that makes 24 jumps, and 30 with the share that both passes miss, 10 to 55 is the 95% range. That is about one jump in each of these cubes, so expect something like a thousand in the whole set. 2 of the 30 places nobody had marked were called a jump too. A third check could confirm neither of those, and it could not tell at 2 of the 8 jumps either. So the real number may well be lower.

**Places.** These lie on papyrus that is more than half a sheet away from every line and not masked. Of 300 places 60 were known ones, and both passes read all 60 right. Of the other 240 one pass called 2 a sheet without a line and the other 14, with those 2 among them. When the 14 were checked once more, 7 stood (3 clear ones, 4 likely ones), 4 could not be told and 3 are loose layers of a sheet that has its line.

A wider mask would not help. The jumps don't lie nearer to the masked parts than places without a fault do.

## What I wanted to reach

These limits were fixed before the first cube was read. Two of them were missed by a little.

| | wanted | came out |
|---|---|---|
| sheets with the same number in both counts | 99% or more | 99.2% |
| steps inside both packs that part | 1% or less | 0.3% |
| the same with one cube alone | 2.5% or less | 2.1% |
| marked borders in a cube, all of them | 13 or less | 12.9 |
| papyrus with a number, as a mean over the cubes | 75% or more | 76.6% |
| strips that show one sheet for one number | 99.5% or more | 99.4%, missed |
| steps inside a pack where the count of Brilliant Nodes agrees | 98% or more | 97.7%, missed |

In KOLLEMA 2 the last one was 205 of 208. They use KOLLEMA in their own tests, so the two counts aren't fully independent. Here every step counts once too, and it only counts as agreed if every pair of points of theirs on it says so. At 15 of the steps where the two counts part, pictures of the scan were checked, mixed with 15 others. Eight can't be told, six show one step from sheet to sheet, and at one both points lie on the same sheet.

## Places

1,400 places were picked at random before the first one was read, and the papyri took turns. Each papyrus first gave its places from the hardest third of an older list, then the rest of that list, then new places on a grid. No two cubes touch, there are at least 64 voxels between them, and none of them lies on one of the first hundred. 17 places were given up before the count, 16 of PHerc. MAN. 5 because they hold too little papyrus and one because a piece of its scan could not be fetched. 40 cubes were left out after the count. One run broke off, and at 39 a second program found a fault. It reads only the finished files and asks: are the numbers at 400,000 places those of the solver, is there papyrus under every number, does the mask give a reason wherever a number is missing, does every sheet lie on the line of its number, does the card count right. 11 of the 40 are from PHerc. MAN. 5 (of 17 that were counted), 7 from PHerc. 826 (of 34), 5 from PHerc. MAN. B (of 33), and 17 from 13 other papyri, one or two each. At 29 cubes two packs touch and no border is named there, at 9 some numbers have no pack, at 3 a sheet file names another pack than the cube, and at 2 numbers that hold more than two sheets of papyrus carry no mark. Some have two of these faults. None was left out for how its numbers look. `places.csv` names the fault of each. 370 places were not reached before the time was up.

The six cubes that are left of PHerc. MAN. 5 have a number on only 4 to 18% of their papyrus, and 13 other cubes on less than half. `cubes.csv` has the share of every cube, and `weak` marks the eight under 35%.

## Where the scan has a break

In the scans of PHerc. 841, 358 and 846B the outer pass sits a little beside its place, from about 1,680 voxels off the turning axis outward ([villa #3165](https://github.com/ScrollPrize/villa/issues/3165)). That start was measured in PHerc. 358 and taken over for the other two. 48 cubes reach over this ring (`outer_pass` in `cubes.csv`). It cuts 25 of them, a sheet that crosses it there can have a small break, and `known_places.csv` has a voxel on the ring for each. The other 23 lie wholly outside, where everything has moved alike. All 48 have a number on 80.5% of their papyrus, the rest of the set on 77.2%.

## A test to keep apart

`split` in `cubes.csv` says `test` for 132 cubes: PHerc. 306B, 814, 1299 and 1447, picked at random (seed 20261228). Everything else is `train`. If you train on the first hundred too, leave out their cubes from these scrolls.

## One correction, worked through

In PHerc0332_z07488_y02304_x02304 a fibre that the team traced by hand goes over a marked border, near the voxel 190, 390, 296 of the cube. Before the border the number along the fibre is -0.81, in pack 1. Behind it, in pack 6, it's 1.30. A fibre stays in its sheet, so pack 6 has to come down by two:

```python
import cubes
c = cubes.load('cubes/PHerc0332_z07488_y02304_x02304.zarr', scan=False)
c = cubes.shift(c, -2, packs=[6])
```

Now the fibre reads -0.81 before the border and -0.70 behind it. If you find a sheet without a number between 4 and 5, `cubes.shift(c, 1, above=4.5)` makes room for it. What helps me most is an issue with the name of the cube, the step, what you saw there, and the new array or the sheets you changed.

## Files

An archive holds up to ten cubes of one papyrus. A cube travels in a small form. The program that wrote the cubes built each of them again out of the small form and compared every voxel before the cube went in. `archives.csv` has the sha256 of every file. Every array and mask bit is described in the [README of KOLLEMA 2](https://github.com/AndreasHad04/kollema/blob/main/kollema2/README.md#what-is-in-a-cube). In 104 cubes the way out of the scroll isn't known (`way_out_known` is 0 in `cubes.csv`), there the numbers may rise towards the middle.

`fix_here/NAME.csv` has one row for each place. First come the borders of the packs, the lowest price first, then the steps that came near the limit, then the pieces of papyrus that were left out, the largest first. For a step the row leads to a spot where its two sheets lie side by side, so you can see both (`z y x`, the two files, and the same spot in voxels of the sheet files, `file_z file_y file_x`). `doubt_z doubt_y doubt_x` is the voxel between the two sheets where the step is least sure, half of them lie more than 54 voxels away from that spot. Follow both sheets from one to the other and count again. That works for 81% of the borders. In the others `side_by_side` is 0 and `why` says it: at 1,407 neither of the two sheets has a surface in the cube, at 926 one of them has none, and at 24 the two never lie side by side.

A sheet file can hold several parts that don't touch, with empty points between them (`parts` in `sheets.csv`). Two points beside each other in a row or a column are never more than 12 voxels of the cube apart, that's three steps of the grid. `area_cm2` is the area of a sheet. The whole squares of its file hold about 95% of it, the rest is the strip along the edge that is narrower than a square. In 6,939 of the 41,480 files parts of a sheet lay over each other or touched when it was flattened. Where they lay over each other the file has only one of them. For these files `area_cm2` is what they still hold. At 358 files that's less than 70% of the sheet. The numbers in the cube aren't touched by this.

**Which voxels.** The sheets lie in voxels of the scan at full size, so VC3D shows them in the right place. 128 cubes from six papyri were cut from a 2.4 um scan at a quarter of its size (their card says level 2). There one voxel of the cube is four of the sheet files: file = 4 x (origin + voxel) + 1.5. `z y x` and `doubt_z doubt_y doubt_x` in `fix_here` count in voxels of the scan at the level of the card, `borders.csv`, `known_places.csv` and `fibre_changes.csv` count from the first voxel of the cube.

**Labels.** `python cubes.py labels cubes/NAME.zarr` writes the shift and the scale for villa's `voxelize_objs`, so that the labels lie on the voxels of the cube. I painted two cubes with the version of 28 November. PHerc0332_z07488_y02304_x02304 has 40 sheets and 8.0 million labelled voxels (56 s with two workers), PHerc0846B_z12096_y03840_x06336 35 sheets and 8.1 million (22 s). No voxel belongs to two sheets. The labels lie where the numbers of the cube are whole: in the middle 0.03 of the way to the next sheet beside it, and on the worst sheet 95% of the voxels are under 0.1. With the labels moved by 3 voxels the middle is 0.13 and 0.17. The marked borders don't show in such a label volume, `borders.csv` names them.

| file | content |
|---|---|
| `origins.csv` | where every cube starts: z, y, x of its first voxel, the voxel size and the address of the scan |
| `cubes.csv`, `sheets.csv` | every cube and every sheet, with the columns of KOLLEMA 2. `numbers` counts the numbers that have a sheet file. The arrays and the web page have a few more, whose sheets are too small for a file. `steps` and `marked_steps` count the steps where both sheets have a file |
| `papyri.csv` | the same for every papyrus: cubes, share with a number, share of the steps that are marked, weak cubes |
| `borders.csv` | the steps between two sheets that cost little: the two numbers, the price (the lower, the more doubtful), the voxel between the two sheets where it is weakest, the packs on both sides. `border` is 1 for a marked border and 0 for a step that only came near the limit. `way` 1 means that one sheet more would cost least, -1 one less. `why` says what speaks against the count: its price, or strips that fit another count better. `fibres_more` and `fibres_less` say how the strips would fit with one sheet more or less, below 0 is worse than now (empty where they can't be read). `weight` is the papyrus between the two lines, 1 is one sheet |
| `fix_here/NAME.csv` | where to look first in a cube, in the archives |
| `known_places.csv` | faults that are known, with cube and voxel, and the cubes that the outer pass cuts |
| `fibre_changes.csv` | where the number changes along a fibre that the team traced by hand: the voxel, the number before and after, at a marked border or inside a pack, what the scan shows there |
| `whole_count.csv` | 554 places in 46 cubes where my count of the whole scroll gives a sheet another number than the rest of its pack: cube, pack, sheet, the turn in the whole scroll, by how much it is off, the voxel in the cube, about how many voxels of papyrus |
| `places.csv` | every place that was picked and what became of it |
| `reserved_cubes.csv` | how far every cube lies below the part that the 3D ink prize keeps back |
| `archives.csv`, `SHA256SUMS` | which archive holds a cube, and the hashes |
| `first100_sheets.zip`, in the release | the sheet files of the first hundred cubes once more. In 389 of the 4,085 files of v2.0 some neighbours in the grid lie far apart in the scan, here their parts are set apart |
| `score.py` | asks what your model does in these cubes, as in KOLLEMA 2. With `--control` it needs about 6 GB of memory |

## The test of use

**Does a net get better from these cubes?** I tried it before this release, with the questions and the bar written down first. Winding surface model v3 was trained on for 5,000 steps on 90 of the first hundred cubes. Then the net before and the net after answered the same 44,993 questions along the fibres that the team traced by hand on PHerc. 332, 1451, 139 and Paris 4, four papyri that gave no cube to the training. Do two places on one fibre get the same number, and are the sheets between two passes of a fibre counted right?

The first try says no. As a mean over the four papyri and the two kinds of question 87.6% of the answers are right after the training and 87.7% before it. On ten cubes of other papyri that were kept out the net came a little closer to our numbers, 72.1% of the papyrus had the right one and 69.8% before, but that is our own ruler.

A second try took only the count from the cubes, kept the net's own way inside a sheet and trained where the net counts wrong. On 44,142 new questions the two nets of this try have 88.88% and 88.83%, the net before it 88.77%. That is no more than chance. The 48 cubes of PHerc. 139 with the most hand traced lines, counted with the new net, change their number 28 times on 2.93 m of those lines, counted with the old one 30 times. So I can't show yet that training on these cubes helps a net. What they are good for is a start for correcting by hand, and a count to hold another one against.

This work was supported by computing time awarded on the Aphroditi infrastructure of the High Performance Computing and AI Facility of The Cyprus Institute under project ID 423.
