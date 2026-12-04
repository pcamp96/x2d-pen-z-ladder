"""Z-ladder test for a pen plotter holder on a Bambu Lab X2D.

Draws one short line per Z step, from high to low. The first line that leaves
ink is your touch height. Lines at whole-millimetre Z values are longer, so you
can count them like a ruler. No heating, no extrusion, no homing.

Each run writes two files:
  *.gcode          the real test
  *-DRYRUN.gcode   the same path 10 mm higher, so the pen never touches

Usage:
  python make_z_ladder.py --touch 37.5          # centre the ladder on a rough guess
  python make_z_ladder.py --high 41.5 --low 35  # or pick the range yourself
"""
import argparse

X0, PITCH = 68.0, 5.0      # first line X and spacing (nozzle coordinates)
Y0 = 110.0                 # line start Y (nozzle coordinates)
X_MAX = 200.0              # keep the test well inside the X2D bed
SHORT, LONG = 15.0, 25.0   # line lengths; LONG at whole-mm Z values
DRAW_F, TRAVEL_F, Z_F = 1500, 3000, 600
DRY_OFFSET = 10.0


def build(z_high, z_low, step, offset, name):
    zs, z = [], z_high
    while z >= z_low - 1e-9:
        zs.append(round(z, 3))
        z -= step
    if X0 + PITCH * (len(zs) - 1) > X_MAX:
        raise SystemExit("Too many lines for the bed. Use a bigger --step or a smaller range.")
    safe = z_high + 4.0
    label = f"DRY RUN (+{offset:.0f} mm) " if offset else ""
    g = [f"; X2D pen Z-ladder {label}Z {z_high:.2f} -> {z_low:.2f}, step {step}",
         "; Home from the touchscreen WITHOUT the holder, then attach it and run this file.",
         f"; Long lines = whole-mm Z values. Line 1 (far left) is Z {z_high:.2f}.",
         "M104 S0 ; nozzle heater off", "M140 S0 ; bed heater off", "M106 S0 ; part fan off",
         "G21", "G90",
         f"G1 Z{safe + offset:.2f} F{Z_F} ; move the bed to a safe height before any XY move"]
    for i, z in enumerate(zs):
        x = X0 + i * PITCH
        length = LONG if abs(z - round(z)) < 1e-6 else SHORT
        g += [f"; line {i + 1}: Z {z:.2f}",
              f"G1 X{x:.2f} Y{Y0:.2f} F{TRAVEL_F}",
              f"G1 Z{z + offset:.3f} F{Z_F}", "M400", "G4 P150",
              f"G1 Y{Y0 + length:.2f} F{DRAW_F}",
              f"G1 Z{safe + offset:.2f} F{Z_F}", "M400"]
    g += [f"G1 Z{safe + 20 + offset:.2f} F{Z_F} ; drop the bed so the holder comes off easily",
          "M400", "; end"]
    with open(name, "w", newline="\n") as f:
        f.write("\n".join(g) + "\n")
    return zs


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--touch", type=float, help="rough touch Z; the ladder runs from touch+3.5 down to touch-3")
    p.add_argument("--high", type=float, help="first (highest) Z")
    p.add_argument("--low", type=float, help="last (lowest) Z")
    p.add_argument("--step", type=float, default=0.25, help="Z change per line (default 0.25)")
    p.add_argument("-o", "--out", help="output name without .gcode")
    a = p.parse_args()
    if a.touch is not None:
        high, low = a.touch + 3.5, a.touch - 3.0
    elif a.high is not None and a.low is not None:
        high, low = a.high, a.low
    else:
        p.error("give --touch, or both --high and --low")
    if low < 1.0:
        raise SystemExit("Lowest Z under 1 mm risks the nozzle hitting the bed. Raise the range.")
    if high <= low:
        raise SystemExit("--high must be above --low.")
    base = a.out or f"z-ladder-{high:g}-to-{low:g}"
    zs = build(high, low, a.step, 0.0, base + ".gcode")
    build(high, low, a.step, DRY_OFFSET, base + "-DRYRUN.gcode")
    print(f"{base}.gcode and {base}-DRYRUN.gcode: {len(zs)} lines, Z {high:g} -> {low:g}")


if __name__ == "__main__":
    main()
