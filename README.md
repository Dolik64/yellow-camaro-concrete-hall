# Worn yellow 1977 Camaro in Blender: sunset meadow and concrete hall

![Worn yellow 1970s Camaro on a dirt track in dry golden grass, low sun behind a tree](images/camaro_meadow.png)

**Sunset meadow:** a dry hilltop with tall golden grass, an old tree, a shed, a fence and mountains in the haze, lit by a low sun. The place is a free interpretation of the mood of the 2007 film, not a copy of a real location.

![Worn yellow 1970s Camaro in a wet concrete hall](images/camaro_hall.png)

**Concrete hall:** a parking hall built and lit in Blender: stained concrete, wet asphalt, daylight from the open side and ceiling tubes.

Each scene has its surroundings, lights, a camera set for one shot and car materials (sun-faded matte paint with rust, dusty chrome, tyres, glass).

**The car itself is not included.** It is somebody else's model, so you download it from its author and one script rebuilds the picture from it.

![Front wing in the evening sun: faded paint, rust, tyre and alloy wheel](images/detail_meadow.png)

![Front wing in the hall: faded paint worn down to primer and rust](images/detail.png)

## Open the scenes

You need [Blender](https://www.blender.org/download/) 5.3 or newer.

1. On GitHub choose **Code > Download ZIP** and unpack it.
2. Open `sunset_meadow_scene.blend` or `concrete_hall_scene.blend`.
3. Press F12 (Numpad 0 shows the camera view).

To use your own car, put it where the empty `CAR_GOES_HERE` stands (it marks the size; the front faces -Y) and give it the materials from the file.
In **Scene Properties > Custom Properties** the sliders `Fade` (sun damage), `Wear`, `Dust` and `Clearcoat` (brings gloss back) change the paint and `Wetness` changes the ground in the hall.
The meadow is built for its camera; from other sides it is not finished. The meadow file uses smaller sky and tree textures to keep the download reasonable.
The dirt and scuffs are placed for this car and this position.

## Rebuild the picture with the car

1. Download [2007/ROTB Bumblebee 1977 Camaro (RIGGED)](https://sketchfab.com/3d-models/2007rotb-bumblebee-1977-camaro-rigged-ed969326f4b34381819a43959a7e9634) by **D4U2** from Sketchfab in the original format (a free account is needed) and unpack it.
2. Run this in the folder of this project:

```bash
blender -b --python scripts/build_car.py -- /path/to/unpacked-download camaro_in_hall.blend
```

For the meadow add `meadow` at the end. The first run also downloads about 225 MB of free models and textures from Poly Haven into `meadow_assets/`:

```bash
blender -b --python scripts/build_car.py -- /path/to/unpacked-download camaro_in_meadow.blend meadow
```

The build takes about a minute, leaves the download unchanged and saves a new file with the car in place. The steps are in `scripts/stages/`:

| Stage | What it does |
|---|---|
| `build`, `finish` | loads the textures, sets up the camera, adds tyre lettering and hub caps |
| `geometry`, `nose` | corrects length, wheelbase and stance, smooths the panels, adds grille blades and headlight rings |
| `look`, `stage`, `controls` | first materials, the hall, the sliders |
| `panels` | joins the roof, pillars and front wings into continuous sheet metal |
| `realism` | first version of the worn paint, still glossy; chrome, tyres, asphalt, concrete, daylight |
| `doors` | joins the two halves of each door so no seam shows |
| `patina` | replaces the shiny paint with old single-stage paint: chalky on top, worn through to primer and rust, scratches and rain streaks |
| `meadow` | only with `meadow`: replaces the hall with the hilltop, scatters the grass, bushes and stones, sets the sun and the haze |

The result is meant for still pictures. The original rig is not adapted to the changed body.

## Render from the command line

```bash
blender -b camaro_in_hall.blend --python scripts/render.py -- preview.png 50 48
```

The numbers are the size in percent (100 = 1920 x 1080 px) and the samples.

## Credits and licences

There is no single licence for everything here:

| What | Licence |
|---|---|
| Hall, meadow, lights and materials in the two `.blend` files, except the items below | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `scripts/` | MIT, see `scripts/LICENSE` |
| Daylight image inside the hall scene: [Courtyard](https://polyhaven.com/a/courtyard) by Greg Zaal, Poly Haven, as shipped with Blender | CC0 |
| Inside the meadow scene, from [Poly Haven](https://polyhaven.com): models grass_medium_02, wild_rooibos_bush, searsia_lucida, island_tree_02, namaqualand_stones_01, dry_branches_medium_01, barrel_03; textures dry_ground_rocks, withered_grass, rusty_corrugated_iron, weathered_planks; sky syferfontein_1d_clear_puresky | [CC0](https://polyhaven.com/license) |
| `textures/` (scratches, stains, chips; also packed in the scene): Scratches003, SurfaceImperfections001, 003 and 013, PaintedMetal002 from [ambientCG](https://ambientcg.com) | [CC0](https://docs.ambientcg.com/license/) |
| `images/` and any render that shows the car | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the credit below |

The car in the pictures: "2007/ROTB Bumblebee 1977 Camaro (RIGGED)" by D4U2, CC BY 4.0. Changes: corrected proportions, smoother and joined panels, new materials, added details.
Its author names these sources: the body from [Chevrolet Camaro 1975](https://sketchfab.com/3d-models/chevrolet-camaro-1975-c3d7049fdb03417183060d45f14b4ceb) by Q.SARDOR (CC BY 4.0), and the interior, materials and undercarriage from two Steam Workshop items
([1](https://steamcommunity.com/sharedfiles/filedetails/?id=2905783822), [2](https://steamcommunity.com/sharedfiles/filedetails/?id=899553835)). Those two pages do not state a clear licence, which is one more reason why no car files are here.

This is unofficial fan work. It is not connected to, sponsored or approved by General Motors, Hasbro, Paramount or BFGoodrich. Their names and logos belong to them.
