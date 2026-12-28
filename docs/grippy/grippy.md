# Grippy: a helping hand that knows the job

28 December 2026. A direction for later, after the plain motor kit works. Nothing here is built.

## The scenario

I bought a device called Grippy, and it takes voice commands. I turn it on and say:

> **Me:** Hey Grippy, we are going to work on this [X] project.
>
> **Grippy:** (checks the project history and its parts) OK, just let me know when you are ready and we can start. Are you going to start with [part Y] now?
>
> **Me:** No, let's sort out [part Z] first.
>
> **Grippy:** OK, the grips are open 5 mm, ready to hold it.

The motorized vise is a partial answer to what people ask for. It can be one of several "hands". The smart one opens and closes on request and knows what it is holding.

First sketches of a small Grippy hand are in [concepts/notes.md](concepts/notes.md).

## Who needs a helping hand

People who work with small parts and keep swapping them, and anyone who wants a third hand. On 28 December 2026 we searched seven subreddits. We read post titles and openings only, not the comments.

| Group | What we saw | Posts | Fit |
|---|---|---|---|
| One-handed crafters | Wanting something that holds anything while they repair or make | [holds anything, one hand](https://reddit.com/r/disability/comments/uu9x12/is_there_any_product_can_hold_anything_for_one/), [aids for crafting](https://reddit.com/r/disability/comments/rnwkkm/disability_aids_for_crafting/), [crafts with one arm](https://reddit.com/r/disability/comments/11ueb5v/any_crafts_that_would_be_feasible_for_someone/) | Best |
| Model makers | Shaky hands, broken thumbs, arthritis, tiny parts that fly off | [third hand for tiny parts](https://reddit.com/r/modelmakers/comments/19ami97/3rd_hand_tool_for_tiny_parts/), [broken and arthritic hands](https://reddit.com/r/modelmakers/comments/lst75d/to_all_my_arthritic_and_broken_old_modelers_what/), [holding while glue dries](https://reddit.com/r/modelmakers/comments/rblpu3/holding_models_together_while_glueing_drying_of/), [holding to sand](https://reddit.com/r/modelmakers/comments/1286u4k/how_do_you_hold_small_parts_that_you_are_trying/), [small parts tool](https://reddit.com/r/modelmakers/comments/z0z7t5/tool_for_small_parts_holding_placing_manipulating/) | Good |
| Jewellery | Third hand tweezers that warp, vises for odd shapes | [warping tweezers](https://reddit.com/r/jewelrymaking/comments/11qg5a8/third_hand_tweezers_are_warping_as_im_using_them/), [irregular pieces](https://reddit.com/r/jewelrymaking/comments/y4ev2a/vices_for_irregular_pieces/) | Some. Soldering heat matters |
| Miniature painting | Holding tiny parts, mostly solved with handles and chucks | [small pieces](https://reddit.com/r/minipainting/comments/1ffscit/how_do_you_guys_hold_small_pieces/), [alternatives to pinning](https://reddit.com/r/minipainting/comments/16srooq/are_there_alternatives_to_pinning_for_holding/), [chuck holder](https://reddit.com/r/minipainting/comments/1fm75im/i_designed_a_3dprintable_miniature_holder_that/) | Weak |
| Hand sewing (r/sewing) | Mostly sore fingers | [finger protection](https://reddit.com/r/sewing/comments/lj6d8m/handsewers_how_do_you_protect_your_fingers/) | Poor, as searched |
| Fly tying, miniatures | Nothing clear about swapping parts | [vise knockoffs](https://reddit.com/r/flytying/comments/1x2hqr2/about_these_vises/) | Unknown |

The need to hold small parts is real. We saw nobody ask for a motorized or voice-controlled holder. These searches do not change the 25/100 score in the [first research](../research/report.md), which covered electronics and woodworking and left these groups out.

## What Grippy would need

| Part | What it does | Where it runs |
|---|---|---|
| Voice | Wake word "Hey Grippy" and speech to text | Phone or computer app. The ESP32-C3 board has no microphone |
| Assistant | Keeps the project, its parts and history, and picks the next step | App with an AI model |
| Link | Sends commands such as "open to 5 mm" | Wi-Fi or Bluetooth to the ESP32 |
| Jaw position | Opens to a set width | Motor encoder, zeroed by closing the jaws fully |
| Knowing the part | Looks up the saved width and grip force for a named part | App. The vise can measure width at contact, but cannot recognise a part without a camera |
| Holders | Vise first, then soft jaws, tweezers or clips on the same drive | Printed, swappable |

## Safety

- Voice can mishear. Grippy says what it will do, and closes with a very light force until confirmed.
- Ask before opening, because an open jaw drops the part.
- A physical stop button and the hand knob stay.

## Changes to the vise for these users

- An optional foot switch jack, since a button still takes a hand.
- Soft, swappable jaws and a light first grip for thin parts.
- A way to tilt and rotate the work.

## Steps

1. Build the button version (v3) and measure real grip and position accuracy.
2. Add commands over Wi-Fi or Bluetooth: open to a width, close, stop.
3. Try a phone app with voice and a saved parts list.
4. Ask in r/modelmakers and a one-handed community how they hold parts now. Check each subreddit's rules first.

The vise opens 25 mm at most, so larger parts need a different holder. The name "Grippy" has not been checked for trademarks.
