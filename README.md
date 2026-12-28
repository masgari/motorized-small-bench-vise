# Motorized small bench vise

An idea for a bolt-on motor kit for the small clamp-on bench vises sold on AliExpress. Press a button and the jaws close on the part. Press it again and they tighten. The vise itself needs no drilling.

**Status, 26 December 2026:** a concept on paper. Nothing has been built, and nobody has measured a real vise yet. Version 3 of the design looks worth spending some time on at some point.

[![Concept v3: a cutaway of the vise with the motor pod on its front, side, front, top and 3D views, the drive parts in order, the electronics blocks, and how the buttons work](docs/motorized-bench-vise/concept-v3/overview-a4.svg)](docs/motorized-bench-vise/concept-v3/overview-a4.svg)

Print it: [one A4 page, PDF](docs/motorized-bench-vise/concept-v3/overview-a4.pdf). Larger drawings: [mechanical](docs/motorized-bench-vise/concept-v3/mechanical.svg), [views](docs/motorized-bench-vise/concept-v3/views.svg), [electronics](docs/motorized-bench-vise/concept-v3/electronics.svg), [how it works](docs/motorized-bench-vise/concept-v3/how-it-works.svg).

## How it works

| You do | The vise does |
|---|---|
| Press Close | Closes, slows down near the size of the last part, and stops on contact |
| Press Close again | Tightens to the set grip, then turns the motor off. The screw holds the part |
| Press Open | Backs off about 3 mm. Hold the button to open fully |
| Press anything while it moves | Stops |
| Pull the knob out about 8 mm | Frees the gears, so you can turn the screw by hand without power |

On this vise only the rear jaw slides. The screw head spins in place, so the motor can stay fixed to the body. A small N20 motor below the screw turns it through a pair of gears.

The motor current rises when the jaws touch the part, and the encoder shows the motor slowing down. The ESP32 uses both to detect contact.

## Main parts

| Part | Job |
|---|---|
| ESP32-C3 mini board with a 0.42" screen | Runs everything. Its own USB-C port is the only power jack (5 V) |
| N20 gear motor, 6 V, about 100:1, with encoder | Turns the screw |
| DRV8833 motor driver | Runs the motor both ways and caps its current |
| INA219 current sensor | Measures motor current |
| 470 µF capacitor | Steadies the 5 V supply when the motor starts |
| Two push buttons | Close and Open |
| 14 and 24 tooth gears, hex hub, sliding sleeve, hand knob | Replace the original handle |
| Pod, motor support, two side plates, two M3 bolts | Hold it all and grip the vise's column |
| VL53L4CD distance sensor (optional) | Measures the gap between the jaws |

The estimated grip is about 7 kgf. That should suit circuit boards and light craft work, but not sawing or heavy filing.

## What already exists

Motorized vises are not new. These two are the closest:

| | [MakaGiC VS01](https://www.makagic.com/products/makagic-vs01) | [kkambos PCB vise](https://www.hackster.io/news/this-atmega328p-powered-vise-upgrade-takes-the-effort-out-of-clamping-your-pcbs-1ee815278357) |
|---|---|---|
| What it is | A finished product | A 2021 DIY upgrade using an ATmega328P |
| Cost | $188 | About $15 of new parts and 30 hours of work |
| Stops at a set grip | Yes, adjustable | No. The builder dropped it as not worth the complexity |
| Speed | Up to 19 mm/s | Full travel cut from 30 s to 8 s |
| Other details | 125 mm opening, 7 kgf grip, 1.8 kg | Opens and closes under power |

The VS01 figures come from its maker. The [research report](docs/research/report.md) lists more builds, including a student project, a commercial kit and several Instructables.

We did not find a documented, openly licensed kit that motorizes a cheap mini vise and stops at a set grip. This project would aim at that.

## Do people want it?

Probably not many. A light search on 26 December 2026 covered 14 threads in 10 communities and scored the idea 25 out of 100, with medium confidence.

![Three overlapping circles comparing the needs behind the idea, what competitors offer, and what people ask for](docs/research/venn.svg)

People do dislike slow cranking, but quick-release vises already fix that on larger vises. We found almost no demand for automatic closing. The score measures demand, so this can still be a good project to build for fun.

Read the [full report](docs/research/report.md), the [scores](docs/research/scores.md) or the [search notes](docs/research/queries.md). The report came before the drawings, so some of its advice is older than v3. It prefers a larger 25 mm motor, for example, while v3 uses an N20 to stay small and accepts the lighter grip.

## Before building

1. Remove the handle and turn the screw with a cordless drill for a week, starting at the lowest clutch setting. If you go back to the handle, stop there.
2. Measure the screw head, the handle hole and the width of the column. The drawings scale most vise sizes from a [seller's photo](aliexpress-small-bench-vise-with-dimentions.png), and the widths are guesses.
3. Test the motor, gears and current sensing on the real screw before printing the full pod.

## Later: Grippy

A voice-controlled helping hand that knows the project and its parts. See [the Grippy scenario and who might use it](docs/grippy/grippy.md) and the [cost and price estimate](docs/pricing/pricing.md) for the plain motor kit.

## Files

| Path | Contents |
|---|---|
| [idea.md](idea.md) | The original idea |
| [docs/research/](docs/research/) | What exists, what people ask for, and the scores |
| [docs/motorized-bench-vise/concept-v3/](docs/motorized-bench-vise/concept-v3/) | Current design |
| [concept-v2/](docs/motorized-bench-vise/concept-v2/), [concept-v1.svg](docs/motorized-bench-vise/concept-v1.svg) | Earlier designs, kept for comparison |

A Python script with no extra packages draws the v3 SVGs. To change them, edit `draw.py` and run:

```bash
python3 docs/motorized-bench-vise/concept-v3/draw.py
```

The PDF is a separate export, so the script does not update it.
