# X2D pen Z-ladder

Test G-code for finding the right pen height when you turn a Bambu Lab X2D into a pen plotter.

The file draws a row of short lines, each 0.25 mm lower than the one before it. The first line that leaves ink is where the pen touches the paper. Pick the line you like best, and that's your Z draw height for [BambuPlot](https://joep648.github.io/BambuPlot/) or any other plotter G-code generator.

Tested on an X2D with the [Plotter pen holder for Bambu Lab X2D](https://makerworld.com/en/models/2886015) and a ballpoint pen. The files ran from a USB drive.

## What the files do

- Turn off the nozzle heater, bed heater and part fan
- Move the bed to a safe height before any sideways move
- Draw 27 lines from left to right, starting high and stepping down 0.25 mm per line
- Drop the bed 20 mm at the end so you can take the holder off

They don't home, heat or extrude.

Every test comes with a `-DRYRUN` version that runs the same path 10 mm higher, so the pen never touches. Always run that one first.

## How to use it

1. **Guess your touch height.** Measure how far the pen tip sits below the nozzle, then add the thickness of whatever is under the pen: paper, a backing sheet, a notebook. That's your rough touch Z.
2. **Pick a file** from [`gcode/`](gcode/) whose range has your guess near the middle. For a 23 mm pen on a 14.5 mm notebook (about 37.5), use `z-ladder-41.5-to-35`.
3. **Home from the touchscreen with nothing on the bed and the holder off.** Homing presses the nozzle into the bed.
4. Jog the bed down so there's room, put your paper or notebook down, tape it, and clip on the holder.
5. **Run the `-DRYRUN` file** from a USB drive. Watch where the pen travels, and move the paper so the lines land on it.
6. **Run the real file.** Don't home again in between.
7. **Read the result.** Line 1 is on the far left. Long lines mark whole millimetres.

   Z for any line = the file's first Z − 0.25 × (line number − 1)

   For `z-ladder-41.5-to-35`: line 13 is 38.50, and line 18 is 37.25.
8. **Pick your Z draw.** Start with the first line that has ink, then go 0.25–1.25 mm lower until the line looks solid. Ballpoints usually want more pressure than felt tips. Stop well before the line where the pen starts pushing the paper around.
9. **Set Z lift** to Z draw + 4.

If you change pens, paper or what's under the paper, run the test again.

## Making your own range

The included files cover touch heights from about 3 to 46 mm. To make a different range, run the generator. It needs Python 3 and nothing else.

```
python make_z_ladder.py --touch 37.5          # ladder from 41 down to 34.5
python make_z_ladder.py --high 30 --low 24    # pick the range yourself
python make_z_ladder.py --touch 20 --step 0.5 # coarser steps
```

## Things to know

- On the X2D, Z moves the bed. A lower Z means more pen pressure.
- Bambu firmware doesn't support the M0 pause, so you can't home and then wait for the pen inside one file. Home first, then attach the holder.
- The lines are placed by nozzle position (X 68–198, Y 110–135). Your pen is offset from the nozzle, so the ink lands somewhere else. The dry run shows you where.
- Raise the bed slowly the first time and keep a hand near the stop button. You're running G-code you didn't slice.

## License

MIT
