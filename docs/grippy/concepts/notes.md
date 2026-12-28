# Grippy concept sketches

28 December 2026. Rough sketches. Shapes, sizes and gears are only illustrative.

![Current sketch: low motor box with soft jaws on a turntable, on a rounded rectangular plate](sketch-3-low-rect.svg)

`draw_sketch.py` generates this current sketch.

| Sketch | Change | Why |
|---|---|---|
| [1, long arm](sketch-1-long-arm.svg) | First idea | The long arm would shake when the motor runs |
| [2, low, round plate](sketch-2-low-round.svg) | Motor box is the arm, knobs and gears for tilt and turning | Less shake |
| [3, low, rectangular plate](sketch-3-low-rect.svg) | Rounded rectangular weighted plate | Current |

## Current points

- A weighted plate, a turntable set by a geared knob, and a tilt set by a worm knob.
- Two short jaws with soft tips and an infrared beam to notice a part.
- A small N20 worm gear motor, so the jaws hold with the power off.
- Two buttons (Grip, Release) and one RGB light on the fixed plate.

## Behaviour

Grippy should work without being told what to do each time.

| You do | Grippy does | Light |
|---|---|---|
| Nothing | Waits, open | Green, steady |
| Hold a part between the jaws for a moment | Closes gently | Blue, steady |
| Press Grip | Grips a bit harder | Blue, two blinks |
| Press Release while holding the part | Opens and waits | Green, blinking |
| Take the part away | Gets ready again | Green, steady |
| Something goes wrong | Stops | Red, fast blink |

The scenario and audience are in [grippy.md](../grippy.md).
