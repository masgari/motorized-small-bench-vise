# Motorized bench vise: parts cost and selling price

28 December 2026. Prices come from web search results, not from checkout pages, so check each one before ordering. Some listings may be old. UK and US prices are in their own currencies and are not converted, except where marked assumed.

## In short

| | UK | US |
|---|---|---|
| One unit, cheapest marketplaces | about £19 | about $22 |
| One unit, established retailers | about £45 | about $51 |
| Parts per unit at about 50 units (assumed) | about £14 | about $17 |
| Suggested kit price | £39 | $49 |
| Suggested assembled price | £69 | $89 |

Prices exclude the vise (the buyer owns one), the optional distance sensor and delivery. The MakaGiC VS01 sells for $188.

## Parts for one unit

"Market" means AliExpress or eBay. "Retail" means a shop such as The Pi Hut or Adafruit.

| Part | UK market | UK retail | US market | US retail |
|---|---|---|---|---|
| ESP32-C3 board with 0.42" screen | £4.92 [eBay](https://www.ebay.co.uk/itm/168259493755) | £8.00 [Lonely Binary](https://lonelybinary.com/en-uk/products/esp32-c3-oled-board) | $6.96 [eBay](https://www.ebay.com/itm/197952146860) | $8.99 [Lonely Binary](https://lonelybinary.com/en-us/products/esp32-c3-oled-board) |
| N20 motor, 6 V, with encoder | £5.00 (assumed) | £12.30 [Pi Hut](https://thepihut.com/products/adafruit-n20-dc-motor-with-magnetic-encoder-6v-with-1-100-gear-ratio) | $5.25 [AliExpress](https://www.aliexpress.us/w/wholesale-motor-n20-encoder.html) | $12.50 [Adafruit](https://www.adafruit.com/product/4639) |
| TB6612 motor driver | £1.00 (assumed) | £5.19 [Amazon](https://www.amazon.co.uk/tb6612fng/s?k=tb6612fng) | $1.09 [AliExpress](https://www.aliexpress.com/price/tb6612-tb6612fng_price.html) | $5.00 (assumed) |
| INA219 current sensor | £2.81 [eBay](https://www.ebay.co.uk/itm/292349818573) | £7.70 [Pi Hut](https://thepihut.com/products/voltage-current-sensor-ina219-breakout) | $3.00 (assumed) | $9.95 [Adafruit](https://www.adafruit.com/product/904) |
| Buttons, capacitor, wire, connectors (assumed) | £1.50 | £4.00 | $2.00 | $5.00 |
| Screws and bolts (assumed) | £1.00 | £3.00 | $1.20 | $4.00 |
| Printed parts, about 80 g of PLA (weight assumed; [filament price](https://spoolhound.com/pla-price-index)) | £1.44 | £1.44 | $1.60 | $1.60 |
| USB-C cable (assumed) | £1.00 | £3.00 | $1.00 | $4.00 |
| **Total** | **£18.67** | **£44.63** | **$22.10** | **$51.04** |

Optional: a VL53L4CD distance sensor is about £11.26 ([DigiKey UK](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/SATEL-VL53L4CD/16129877)). If you want to add a vise to a bundle, small aluminium ones are about $4 to $8 on [AliExpress](https://www.aliexpress.com/w/wholesale-mini-vise-clamp.html), and they may not match the one in the drawings.

You already own two TB6612 boards, so your own prototype costs about £1 or $1 less.

## Profit per sale

Assumptions, none of them quotes: 50-unit parts cost; packaging £1.50 / $2; marketplace and payment fees of 8% plus £0.20 / $0.30 ([Tindie](https://www.tindie.com/about/sell/) charges 5% plus payment costs); 5% of the price set aside for returns and faults; the buyer pays delivery; labour of £4 / $5 to bag a kit, or £15 / $20 to assemble and test a unit. One-off compliance budget: £2,500 in the UK and $6,000 in the US.

| Product | Price | Cost per sale | Profit per sale | Sales to recover compliance |
|---|---|---|---|---|
| UK kit | £39 | £24.81 | £14.19 (36%) | 176 |
| UK assembled | £69 | £39.71 | £29.29 (42%) | 85 |
| US kit | $49 | $31.07 | $17.93 (37%) | 335 |
| US assembled | $89 | $51.27 | $37.73 (42%) | 159 |

Profit is before income tax, and it does not pay for your design time, a 3D printer or unsold stock. Printing takes machine hours that are not counted here.

## Other costs and rules

| Item | UK | US |
|---|---|---|
| Sales tax | No VAT to charge below the registration threshold (£90,000 turnover, not re-checked today). If registered, a £39 price includes £6.50 VAT and profit drops by that much | Sales tax is added by state. Marketplaces usually collect it |
| Radio and EMC | CE/UKCA paperwork for the finished product. Budget assumes £2,500 of testing | [Part 15 testing of the finished device, about $3,000 to $10,000](https://hubble.com/community/guides/how-using-a-pre-certified-wireless-module-simplifies-your-fcc-path/). The ESP32 board's radio approval only carries over if it is a certified module, and cheap boards often are not |
| Recycling registration | [WEEE small producer, about £30 a year](https://www.recolight.co.uk/compliance/for-lighting/weee-compliance-new-entrants-small-producers/) | Varies by state |
| Import duty on parts | VAT is charged at checkout under £135. Duty relief is [due to end by 2028 or 2029](https://www.scalewith.co.uk/blog/uk-de-minimis-135-import-duty-relief) | The $800 duty-free limit is gone. Third-party sites report [roughly 22.5% to 40% on Chinese electronics](https://www.tariffstool.com/guides/tariff-on-electronics-from-china-2026). The US market prices above may not include it |

A kit sold as electronics for hobbyists may face lighter rules than a finished product, but get advice before relying on that. Product liability insurance is not included, and a motorized clamp can pinch fingers.

## What this means

Selling a kit can make money on each sale, but the US kit needs about 335 sales just to pay for testing, and the [research](../research/report.md) found little demand. A sensible order is to build one for yourself, publish the files free, and sell only if people ask. Selling printed parts and hardware without electronics would avoid most of the radio testing.

Before trusting these numbers, get real checkout prices for the motor and board, weigh the printed parts and time one assembly.
