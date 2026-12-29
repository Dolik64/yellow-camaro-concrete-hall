# Concrete hall: worn yellow 1977 Camaro in Blender

![Worn yellow 1970s Camaro in a wet concrete hall](images/camaro_hall.png)

A parking hall built and lit in Blender: stained concrete, wet asphalt, daylight from the open side, ceiling tubes and a camera set for one shot.
The download has the hall, the lights, the camera and car materials (sun-faded matte paint with rust, dusty chrome, tyres, glass).

**The car itself is not included.** It is somebody else's model, so you download it from its author and one script rebuilds the picture from it.

![Front wing: faded paint worn down to primer and rust, tyre and alloy wheel](images/detail.png)

## Open the hall

You need [Blender](https://www.blender.org/download/) 5.3 or newer.

1. On GitHub choose **Code > Download ZIP** and unpack it.
2. Open `concrete_hall_scene.blend`.
3. Press F12 (Numpad 0 shows the camera view).

To use your own car, put it where the empty `CAR_GOES_HERE` stands (it marks the size; the front faces -Y) and give it the materials from the file.
In **Scene Properties > Custom Properties** the sliders `Fade` (sun damage), `Wear`, `Dust` and `Clearcoat` (brings gloss back) change the paint and `Wetness` changes the ground.
The dirt and scuffs are placed for this car and this position.

## Rebuild the picture with the car

1. Download [2007/ROTB Bumblebee 1977 Camaro (RIGGED)](https://sketchfab.com/3d-models/2007rotb-bumblebee-1977-camaro-rigged-ed969326f4b34381819a43959a7e9634) by **D4U2** from Sketchfab in the original format (a free account is needed) and unpack it.
2. Run this in the folder of this project:

```bash
blender -b --python scripts/build_car.py -- /path/to/unpacked-download camaro_in_hall.blend
```

It takes under a minute, leaves the download unchanged and saves a new file with the car in the hall. The steps are in `scripts/stages/`:

| Stage | What it does |
|---|---|
| `build`, `finish` | loads the textures, sets up the camera, adds tyre lettering and hub caps |
| `geometry`, `nose` | corrects length, wheelbase and stance, smooths the panels, adds grille blades and headlight rings |
| `look`, `stage`, `controls` | first materials, the hall, the sliders |
| `panels` | joins the roof, pillars and front wings into continuous sheet metal |
| `realism` | first version of the worn paint, still glossy; chrome, tyres, asphalt, concrete, daylight |
| `doors` | joins the two halves of each door so no seam shows |
| `patina` | replaces the shiny paint with old single-stage paint: chalky on top, worn through to primer and rust, scratches and rain streaks |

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
| Hall, lights and materials in `concrete_hall_scene.blend` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `scripts/` | MIT, see `scripts/LICENSE` |
| Daylight image inside the scene: [Courtyard](https://polyhaven.com/a/courtyard) by Greg Zaal, Poly Haven, as shipped with Blender | CC0 |
| `textures/` (scratches, stains, chips; also packed in the scene): Scratches003, SurfaceImperfections001, 003 and 013, PaintedMetal002 from [ambientCG](https://ambientcg.com) | [CC0](https://docs.ambientcg.com/license/) |
| `images/` and any render that shows the car | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the credit below |

The car in the pictures: "2007/ROTB Bumblebee 1977 Camaro (RIGGED)" by D4U2, CC BY 4.0. Changes: corrected proportions, smoother and joined panels, new materials, added details.
Its author names these sources: the body from [Chevrolet Camaro 1975](https://sketchfab.com/3d-models/chevrolet-camaro-1975-c3d7049fdb03417183060d45f14b4ceb) by Q.SARDOR (CC BY 4.0), and the interior, materials and undercarriage from two Steam Workshop items
([1](https://steamcommunity.com/sharedfiles/filedetails/?id=2905783822), [2](https://steamcommunity.com/sharedfiles/filedetails/?id=899553835)). Those two pages do not state a clear licence, which is one more reason why no car files are here.

This is unofficial fan work. It is not connected to, sponsored or approved by General Motors, Hasbro, Paramount or BFGoodrich. Their names and logos belong to them.
