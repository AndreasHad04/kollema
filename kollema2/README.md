# KOLLEMA 2: 100 cubes of 512 voxels, sheets numbered, with marks where the count is not sure

An experiment: can a computer give every sheet in a cube of 512 voxels its number, one number over the whole cube, also where the papyrus is pressed? Here are 100 such cubes from 29 Herculaneum papyri. It is a first pass and there are faults in it. It is not tested yet whether the cubes help a model, that test is running.

**How many faults?** The checks and the second counts were made in random cubes and at random places, the shares are over all cubes.

| question | answer |
|---|---|
| Go from one sheet to the next inside a pack of one cube. How often does a second count of the same papyrus say something else? | 5 of 427 steps, at most 2.4% |
| How often does a line leave its sheet? | 10 times on 923.0 cm of line |
| How many sheets have no number of their own? | 5 at 320 random places on papyrus far from every line, that is 0.32% of all papyrus |
| Other people counted some of the same sheets from other maps. How often do both agree on a step inside a pack? | 205 of 208 |
| A sheet is one layer of strips round the roll and one layer up it. How often do the strips show one sheet for a number? | 2177 of 2179 |
| Where may the count be one off? | at 11.8 places a cube on the mean, marked as borders between two packs |
| How much of the numbered papyrus lies in the biggest pack of its cube? | 37.9% on the mean |
| How much of the papyrus has a number? | 77.74 of 100, the mask says why the rest has none |
| How often does the number change along fibres that the team traced by hand? | 4 times on 72.5 cm (PHerc. 139) |

**The same papyrus, counted twice.** Ten cubes were picked at random, and for each a second cube that shares half of its papyrus was read and solved from the start. The rule and what it had to reach were fixed before one of them was read. 312 of 313 sheets carry the same number in both counts, the one that does not is sheet 5 of PHerc0175A_z06336_y04608_x04992. Inside the packs of both cubes the counts part at 0 of 173 steps, so at most 1.7%. That costs 11.4 borders a cube: without the packs only 70.3% of the sheets agree. With one cube alone you know only its own borders, and there the other count says something else at 5 of 427 steps, "How I counted" names them. Ten more pairs were read after that: 317 of 317 sheets, 0 of 160 steps, and 8 of 387 steps for one cube alone. All twenty together: 13 of 814 for one cube alone, so at most 2.5%.

"At most" is the 95 percent limit. The two counts of a pair come from the same solver and the same readings, so a mistake both make alike stays hidden there. The rhythm of the fibres and the weight of the papyrus do not come from those readings, their counts stand under "How I counted".

![Four cubes, the scan beside the numbers](pictures/hero.jpg)

*Four cubes picked at random, one papyrus each, the middle section across the roll. Left the scan, right the same place with a colour for every number, 178 sheets on the four sections. White lines are borders between packs: from one side to the other the count may be one sheet off. Grey is papyrus that is left out, the mask says why. No place that was called wrong or stayed undecided lies within 24 voxels of these four sections. 45 of the 100 cubes have such places, their cards name them.*

https://github.com/user-attachments/assets/ab17ba92-b4b6-4943-a089-5c467935bd77

*Thirty-five seconds: one cube, its sheets lifted apart, and in gold the steps where the count is not certain. [Larger film](https://github.com/AndreasHad04/kollema/releases/download/v2.0/kollema2_4k.mp4). Every cube can be scrolled through [in the browser](https://andreashad04.github.io/kollema/).*

## How to get it

**This version stays as it is.** The files of release v2.0 are not changed and not replaced, `archives.csv` has the sha256 of each, so what you train today you can train again next month. A fault that somebody finds later goes into `known_places.csv` with its cube and voxel, and new cubes come as files of their own.

1. All of it or a part: `python get.py --all`, `python get.py --papyrus PHerc0841`, `python get.py --hard`, or one cube by its name. It checks every file against its sha256. `cubes.csv` lists the cubes, the column `hard` says which were drawn from the hardest third.
2. One cube without a program: https://github.com/AndreasHad04/kollema/releases/download/v2.0/PHerc0841_z09216_y03072_x03072.zip
3. Every zip holds the cube, its sheets and its picture. Opened in one folder they give the layout below. The scan is not in them, `cubes.py` reads it from the public bucket.

## Why

There are many single surfaces and small crops to train on by now, and few cubes of 256 or 512 voxels in which every sheet has its right number, fewest of all in hard places. That is what the people who train the winding models ask for. KOLLEMA 1 has crops of 192 voxels, where a number says only which sheet comes next inside that crop. So I tried cubes of 512, 68 of them picked at random from the hardest third.

## What is in a cube

A cube is one zarr on the voxels of the public scan, 512 x 512 x 512, axes z y x.

**A cube starts 32 voxels after the place in its name, on all three axes.** Cut the scan at `origin_zyx` of its card or with `origins.csv`, `cubes.py` does it for you. The sheets count in voxels of the scan at full size. For a cube whose card says level 2 that is 4 x (origin + voxel) + 1.5.

| array | what it holds |
|---|---|
| `winding` | the number of the sheet at every voxel of papyrus: whole on the line of a sheet, 7.4 is four tenths of the way from sheet 7 to sheet 8. The line runs 7 micrometres from the middle of the papyrus in the middle cube and at most 14 in any, the card has the value and the side. Two neighbouring voxels with a number never lie more than a quarter apart. Empty in air and where it is left out |
| `mask` | why a voxel is left out or doubtful, one bit for each reason |
| `field` | the same number everywhere, air included, every 4 voxels |
| `pack` | which sheets hang together. Inside a pack every sheet has its own number. From one pack to the next the count may be one off, and `borders.csv` has the place and the price of every such step. A pack that hangs on the rest only across open air is named in the card. 0 is a crumb that touches no pack, 0.03% of the voxels with a number |
| the card | scan, place, way of the numbers, faults that were found, what is masked and why |

Every sheet lies beside it as tifxyz for VC3D, 4085 pieces with 556.4 cm2.

```python
import cubes
c = cubes.load('cubes/PHerc0841_z09216_y03072_x03072.zarr', (128, 128, 128), 192)   # scan from the public bucket, number, mask, pack
```

It needs Python 3.12 or newer and `pip install numpy zarr scipy fsspec aiohttp "vc-delta3d[zarr]"`.

`load` gives the numbers as they are stored. For a cube whose scan was also made at 2.4 micrometres it can give the finer voxels too (`level=0`), and then the number is read straight between the blocks of `field`. Held against the stored numbers this reading is off by at most 0.03 of a sheet, in the outer two voxels of a cube by at most 0.38. Where the numbers break from one block to the next it gives none.

`score.py` asks what a model of yours does in these cubes: what share of touching sheets it tells apart, how often its number jumps, and whether two neighbouring outputs carry the same number after they are put together. It knows only the files here.

## What I tried

1. Winding surface model v3 reads the cube in overlapping crops. A crop knows how many sheets lie between two places inside it, and it is often wrong where sheets touch.
2. One number for every place is found for the whole cube at once, so that as few of these answers as possible are broken. Steps along a sheet, steps across and long ways count, and answers that stand alone lose their weight.
3. The papyrus is weighed. Between two whole numbers there should lie one sheet, and a free piece of papyrus should get exactly one.
4. The lines are laid onto the sheets, near the middle of the papyrus, and the places that four tests call were checked one by one.
5. For every step from one sheet to the next the program asks what the cheapest way would be to put one sheet more or one less there. Where that would cost little, the step is a border between two packs. The fibres have a say in it: a sheet has a layer of strips round the roll and one up it, so the direction of the strips swings over and back once a sheet.
6. What cannot be told is masked, with the reason.

The settings were chosen on 36 cubes of PHerc. 139 with hand traced fibres and frozen before a cube of this set was solved. Two earlier forms failed their own bar and were not used. One of them passed the fibre test and still left out thin sheets along their whole length. A fibre cannot show that, only a check of places without a line did.

## Where it fails

- **Pressed packs.** In 42 cubes papyrus fills more than three quarters of the room. There both rims of a sheet can be seen on 62.5% of the area only, in the worst cube on 41.6. Where the rims cannot be seen, there is no telling a right line from a wrong one.
- **The count from one sheet to the next.** 29.9% of the steps are not certain. One sheet more or one less may lie there, and then every number behind it is one off. These steps are the borders of the packs, `borders.csv` has the place and the price of each of the 1179.
- **Sheets without a number of their own.** At 320 places picked at random on papyrus far from every line, 5 were a whole sheet that the count had passed over.
- **Lines that leave their sheet.** 10 on 923.0 cm. The second pass found 9 of 15 jumps that had been put in on purpose, so the true number is nearer 0.36 on 20 cm.
- **Which way is out.** The numbers grow away from the core. In 8 cubes I could not tell the way, their cards say so.
- **Three scans with an outer ring that does not line up.** In the scans of PHerc0841, PHerc0358 and PHerc0846B the outer pass sits beside its place ([villa #3165](https://github.com/ScrollPrize/villa/issues/3165)). Seven cubes come from these scans (5, 1 and 1). All seven lie inside the ring: no corner is more than 1,394 voxels from the turning axis, and the outer pass begins at about 1,680. That start was measured in PHerc0358 and taken over for the other two, which were scanned on the same day with the same camera.
- Every fault that was seen and every place that stayed open stands in the card of its cube with its voxel.

## How I counted

**Lines.** 20 random cubes were checked a second time on bare pictures, without the marks of the first pass. 15 jumps had been put in on purpose. 9 were found at the first try and 13 in the end. The first number is the honest one: jumps that are put in come in pairs on neighbouring lines, and that can be learned. Pages like these hide three kinds of fault: two sheets that swap where they are pressed together without a gap, a line that drifts to the next sheet over hundreds of voxels, and a line that is on the wrong sheet all along.

**Papyrus without a number.** 320 places at random in 80 cubes, all on papyrus that lies farther from every line than half a sheet, mixed with 50 places where the answer is known. Two passes, neither saw the marks of the other.

After these two passes the count was changed in 61 cubes, 10 of the 20 with the lines and 50 of the 80 with the places are among them. Their cards say at which number a sheet more or a sheet less was put. What the passes found stands here as they found it.

**A number that changes across a layer.** Where a layer of papyrus can be followed between two dark rims, its number has to stay. That can be asked on 29.3% of the papyrus. 1.4% carry bit 8 because the number changes there or steps from block to block.

**The same papyrus, counted twice.** 10 cubes at random, and for each a second cube half a side further, read and solved from the start. The halves they share are the same papyrus, so from one sheet to the next both counts have to go on by one. The limit for a border was fixed on ten other pairs before these were read.

You have one cube with its own borders. Inside its packs the other count says something else at 5 of 427 steps, so at most 2.4%. Either of the two may be the wrong one. At 3 of these steps the fibres say clearly that this cube is right. Where neither cube has a border the two counts go apart at 0 of 173 steps, so at most 1.7%. The steps of the first ten pairs where that happens:

| cube | from sheet | to sheet | the other count has there | price here | price in the other cube |
|---|---|---|---|---|---|
| PHerc0175A_z06336_y04608_x04992 | 5 | 6 | one sheet less | 0.55 | 0.15, a border |
| PHercMANB_z15552_y03456_x03456 | 5 | 6 | one sheet less | 0.43 | 0.08, a border |
| PHerc0306B_z08064_y02304_x03648 | 0 | 1 | one sheet more | 0.27 | 0.27, a border |
| PHerc0306B_z07808_y02304_x03648 (a partner, not in this set) | -14 | -13 | one sheet less | 0.47 | 0.12, a border |
| PHerc0211_z06016_y04032_x02304 (a partner, not in this set) | -13 | -12 | one sheet less | 0.34 | 0.05, a border |

What a price means in one cube:

| price of the step in one cube | steps | the other count says something else | in percent | at most, in percent |
|---|---|---|---|---|
| 0.00 to 0.05 | 19 | 1 | 5 | 23 |
| 0.05 to 0.10 | 20 | 4 | 20 | 40 |
| 0.10 to 0.15 | 24 | 4 | 17 | 34 |
| 0.15 to 0.20 | 47 | 4 | 9 | 18 |
| 0.20 to 0.25 | 39 | 5 | 13 | 25 |
| 0.25 to 0.30 | 29 | 2 | 7 | 20 |
| 0.30 to 0.40 | 64 | 1 | 1.6 | 7.2 |
| 0.40 to 0.62 | 105 | 3 | 2.9 | 7.2 |
| 0.62 or more | 264 | 1 | 0.4 | 1.8 |

`cubes.packs` cuts the packs for the price you want, and then the pairs look like this:

| price under which a step is a border | steps without a border in both cubes | where the counts go apart | at most, in percent | largest pack, in percent of the papyrus | borders a cube |
|---|---|---|---|---|---|
| 0.05 | 269 | 8 | 5.3 | 70 | 3.2 |
| 0.10 | 253 | 5 | 4.1 | 63 | 4.3 |
| 0.15 | 239 | 2 | 2.6 | 54 | 5.6 |
| 0.20 | 210 | 1 | 2.2 | 45 | 8.1 |
| 0.25 | 191 | 1 | 2.5 | 41 | 9.9 |
| 0.30 | 173 | 0 | 1.7 | 39 | 11.4 |
| 0.40 | 149 | 0 | 2.0 | 35 | 14.6 |

"At most" is the 95 percent limit, as if every step had been drawn by itself.

**What the pairs cannot see.** Both counts come from the same solver and the same readings of the winding model, so a mistake that both make alike stays hidden there. Two judges do not come from those readings. The rhythm of the fibres (test 3 below) is in step with the count on 2177 of 2179 sheets, and at 97 steps it is the only one that objects, these are borders too. The weight comes out of the scan alone, but the count has used it, so it is the weaker one of the two: 2640 of 2815 sheets weigh between 0.7 and 1.35 of the middle one of their cube, 151 weigh more and 24 weigh less. Where one number holds over 1.9 sheets of papyrus in a patch of 64 voxels, or over 1.5 with an empty line in the middle, it is masked. That takes 3.5% of the papyrus. Of 28 such places picked at random 12 held two sheets or something that is no papyrus, 6 one thick sheet, 10 could not be told from pictures. As a control two neighbouring sheets were put on one number at 200 places at random, and 80% of that papyrus was called.

## My own tests

1. **A count made by other people.** [sheetstack](https://github.com/brilliantnodes/sheetstack) by Brilliant Nodes finds and counts sheets in the public surface maps, it does not use the winding model. The borders here were fixed before its sheets were laid over the cubes. In 32 cubes two neighbouring sheets that it calls certain lie one above the other, at 261 different steps. Inside the packs the count here goes on by one at 205 of 208 of these steps, so it is wrong at most 3.7%. On pictures of the 3 others 1 is right here and 2 cannot be told. At the borders it does at 49 of 52, and at 1 of 1 beyond the last line of a cube. The way out is the same in all 28 cubes where both know it. This judge speaks only where it is certain itself, 151 of the steps lie in pressed cubes.
2. **Fibres the team traced by hand.** On 72.5 cm of fibre in 12 cubes of PHerc. 139 the number changes 4 times. A fibre stays on its sheet, so these are faults. It cannot show a sheet that is missed along its whole length.
3. **The rhythm of the fibres.** A sheet of papyrus is a layer of strips round the roll and a layer of strips up it. On the way through the pile the direction of the strips swings over and back once a sheet. The solver works without it. The winding model reads the scan and may have seen it, but it was not asked for the strips. At 3 steps the count was changed afterwards, because the fibres and the weight both wanted another number of sheets there. On 2179 of 3027 sheets the rhythm is clear, and on 2177 of them it stands at the same place of the number as in the whole cube. As a control I took one line out of windows where all is clear: the rhythm showed it in 983 of 983. One sheet taken out: 1378 of 1380. Untouched windows that it doubted: 3 of 1155. In PHerc0490B_z02880_y04416_x04032, PHerc0490B_z07872_y04416_x03264 it says nothing, the sheets there are folded and lean every way.
4. **A second program** written apart from the first reads the files as you get them and holds them against the scan and the solver: 400,000 places a cube, every reason of the mask, every sheet, every border. 100 cubes, 0 with a fault.
5. **Which side carries the writing.** The layer with the round strips is the one the letters stand on. Its side is known from the rhythm. In 33 cubes the way out was told by something else, and the round strips look to the core in 32 of them. `sheets.csv` has the side of every sheet where the rhythm is clear.

## What did not work

- **One count for a whole cube.** Without the packs two cubes that share a half gave the same number to only 70.3% of the sheets. Somewhere one of the two had a sheet more, and everything behind it was one off. Inside a single cube nothing of this can be seen.
- **Weighing the papyrus to find a missed sheet.** Many windings weigh as much as two sheets in one part and as one in another, with a straight border along the roll. Some of these are joints: the roll was glued together out of shorter sheets, and where two of them lie on each other the papyrus is double for 4 to 12 mm. At 136 joints the team marked by hand on PHerc. 1451 the papyrus between the two neighbours goes from 2.1 to 2.5 sheets. In a single cube such an edge is too faint to tell a joint from a missed sheet.
- **An older count as a judge.** Where it differs from this one, it broke at the border of one of its own tiles about as often as it was right.

## Where it comes from

The first answers come from winding surface model v3 of the Vesuvius Challenge, which is public. Its page names no licence. No other net went into the numbers. The settings were chosen on 36 cubes of PHerc. 139 with the hand traced fibres of the team. 39 cubes come from 13 of the scrolls of the Grand Prize. All of them lie wholly below the top third that is kept back for the judges, the nearest 140 planes below it. `reserved.csv` has the planes and `prove_reserved.py` counts them again.

## Files

| path | content |
|---|---|
| `cubes/NAME.zarr` | a cube: `winding`, `mask`, `field`, `pack`, and its card as the attributes |
| `sheets/NAME/w+012_0/` | every sheet as tifxyz for VC3D |
| `pictures/NAME.jpg` | one section: the scan, the lines, the numbers as colour |
| `borders.csv` | the steps from one sheet to the next that cost less than 0.62: the two numbers, the price, the voxel where it is weakest, the packs on both sides, which way the count may slip. 1179 of its 2079 rows are borders, there the packs on both sides differ. The other 900 lie inside a pack, `cubes.packs` needs them when you ask for another price |
| `known_places.csv` | faults that are known and places that nobody can tell, with cube and voxel. Look here before you train. The first row is about all cubes |
| `origins.csv` | where every cube starts: z, y, x of its first voxel, the voxel size, and the address of the scan these voxels belong to |
| `cubes.csv` | every cube: papyrus, drawn from the hardest third or from all places, share of papyrus with a number, sheets, packs, borders |
| `sheets.csv` | every sheet: pack, area, the side of the round strips |
| `reserved.csv`, `reserved_cubes.csv` | the kept back thirds and the cubes below them |
| `cubes.py` | loads a cube, its scan, a crop, a torch Dataset, packs with another limit |
| `score.py` | asks what your net does in a cube |
| `facts.json` | the numbers of this page |

All of it is 3.22 GB, a cube with its sheets about 31.6 MB.

## Thanks

Winding surface model v3 and the scans are the work of the Vesuvius Challenge, the hand traced fibres of its team. The scans were made by the Vesuvius Challenge and EduceLab. Brilliant Nodes share [sheetstack](https://github.com/brilliantnodes/sheetstack), and its sheets were a test for these cubes.

**What it ran on.** RTX PRO 6000 cards, a few minutes for a cube.

## Licence

Numbers, masks, sheets, tables and code: MIT, copyright Andreas Hadjinicolaou. They hold no grey value of the scan. In my sets of whole scrolls the meshes come together with pictures of the papyrus, and those sets are CC BY-NC 4.0 as a whole. The scans are not in here, they are read from the public bucket and stay under CC BY-NC 4.0. So do the pictures, because they show the scan.
