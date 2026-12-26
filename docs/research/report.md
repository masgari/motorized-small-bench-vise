# Motorized small bench vise: idea overlap check

2026-12-26. Light pass: no earlier customer or competitor research existed.

## Verdict

**Off target.** Score 25/100, confidence medium.

This scores the idea as something other people are asking for. People do dislike slow cranking (N1), but quick-release vises already fix that. We found almost no recent demand for automatic closing (N2, N3). It can still be a good fun project; see "As an open source project".

![Three circles: idea, competitors, community](venn.svg)

| Measure | Value |
|---|---|
| Wanted | 25% |
| Open | 62% |
| Gap (wanted and open) | 0% |

Full table: [scores.md](scores.md).

## It already exists

| What | Motor | Stops at set grip | Hands-free | Notes |
|---|---|---|---|---|
| [MakaGiC VS01](https://www.makagic.com/products/makagic-vs01) | yes | yes, adjustable | optional foot switch | $188, 1.8 kg, 125 mm opening, 7 kgf grip, up to 19 mm/s. Kickstarter 2024: 566 backers, $138,179 |
| [kkambos PCB vise](https://www.hackster.io/news/this-atmega328p-powered-vise-upgrade-takes-the-effort-out-of-clamping-your-pcbs-1ee815278357) (2021) | yes | no, dropped on purpose | no | full travel cut from 30 s to 8 s, about $15 of new parts, 30 hours |
| [Senior project](https://github.com/sirdye26/Motorized-Bench-Vise) (2026) | yes, mains | not confirmed | foot pedal | $250 budget, 400 lb target; slides give no measured result |
| [NevonProjects kit](https://nevonprojects.com/automatic-motorized-bench-vise/) | yes | no | no | switch-controlled |
| Instructables: [2014 electric vise](https://www.instructables.com/electric-vise/), [Panavise mod](https://www.instructables.com/Motorized-Big-Mouth-Panavise-Jr-Modification/), [drill trick](https://www.instructables.com/Motorize-Panavise-Jaws-in-10-Minutes-for-as-little/) | yes | no | no | the drill version costs about $1 |
| [Student report](https://www.scribd.com/document/578157292/bench-vice-report) | no, pneumatic | unknown | IR presence sensor | closest to the sensor idea |

**Not found:** a documented, licensed open source kit that motorizes a cheap mini vise and stops at a set grip. Neither GitHub repo above has a license.

## Is it practical?

Yes for light holding. No for serious woodworking.

### Force and speed

These are estimates, not measurements. They assume an M8 x 1.25 screw, friction 0.12 to 0.20 and a 5 mm collar radius. Measure your own screw first.

| Grip force | Torque needed | Good for |
|---|---|---|
| 70 N (7 kgf, same as VS01) | 0.9 to 1.5 kg·cm | PCBs, small parts |
| 200 N | 2.7 to 4.2 kg·cm | light filing, small wood |
| 500 N | 6.6 to 10.4 kg·cm | sawing, harder filing |

| Motor | Fit |
|---|---|
| N20 | A good [12 V, 160 rpm unit](https://www.pololu.com/product/3043) stalls at 2.5 kg·cm, a theoretical limit. Enough for about 70 N with little margin. 25 mm of travel takes at least 7.5 s |
| 25 or 37 mm DC gearmotor, about 300 rpm | Best choice. 25 mm in about 4 s, with torque to spare |
| NEMA 17 stepper | Works, but it is heavier, needs a driver, and loses torque as speed rises |

### What will be hard

1. **The coupling.** If the handle moves in and out with the jaw, the motor must ride along or drive through a sliding coupling. Check this on your vise first.
2. **Auto-close.** You still have to hold the part in place while the jaws arrive. That is why kkambos dropped it: "I would still have to hold the PCB/object in the correct spot and wait for the vise to clamp it."
3. **Fingers.** An IR sensor cannot tell a finger from a workpiece. IR is also unreliable on dark, shiny or clear material.
4. **Jamming.** A motor that tightens until it stalls may not have the torque to loosen again. Stop below full current when closing, and allow full current when opening.
5. **The casting.** These are light aluminum vises. A strong motor can break one.

## What I would change in the design

| Original | Change |
|---|---|
| Sensor closes the vise | Foot pedal or button closes it. Make the sensor an optional extra |
| Clamp in one go | Close gently to contact, then a second press tightens |
| N20 or stepper | 25 mm DC gearmotor with a built-in encoder |
| Hall sensor to count turns | Use the motor encoder for position, plus motor current to detect grip |
| Press to open | Press to back off about 3 mm; hold to open fully |

The screw should hold its grip with the power off, so the motor only runs while moving. Keep the hand knob as a backup, and make any press during closing stop and reverse the motor.

## As an open source project

Worth doing if it is fun for you. The useful angle is **a bolt-on kit for the cheap vise people already own, with adjustable grip, at far below $188**. Expect a small audience. The kkambos post got 133 points, but several commenters said a plain switch would do.

## What people want that you left out

Holding small work at any angle (N7). "But for soldering you need arbitrary angles." ([r/soldering](https://reddit.com/r/soldering/comments/1qp0ktv/built_my_own_pcb_holder_after_getting_frustrated/)) PanaVise already serves this.

## Evidence against

- "Not essential at all" on quick release ([r/BeginnerWoodWorking](https://reddit.com/r/BeginnerWoodWorking/comments/1ysm7hv/quick_release_vises/)).
- "it was just an extra layer of complexity for minimal 'gain'" on auto-stop ([r/arduino](https://reddit.com/r/arduino/comments/pimucs/the_vise_i_use_to_hold_pcbs_takes_forever_to/)).

## Cheapest next test

Remove the handle, put a cordless drill with an adjustable clutch on the screw, and use the vise that way for a week. Start at the lowest clutch setting.

- If you keep reaching for the drill, build the kit. The clutch setting also hints at the torque you need.
- If you go back to the handle, stop there.

## How sure

- Sure that motorized vises exist, both as a product and as DIY builds.
- Less sure about demand: 14 threads in 10 communities, and most of the demand is about large woodworking vises.
- VS01 figures are the maker's. The two video reviews we checked read as promotional.
- Zero demand found for auto-stop can mean people have not thought to ask for it.
- N6 (return to a known opening) was not searched. Query details: [queries.md](queries.md).
