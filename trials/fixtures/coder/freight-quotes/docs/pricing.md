# Pricing

What a shipment costs, as agreed with the commercial team and finance. This
page is the contract: where the code and this page disagree, the code is
wrong.

## Price lines

A quote is a list of lines. The total is their sum. Lines appear in the order
of this table, and a line that does not apply is left out.

| Kind | Label | Amount | Ledger account | Status |
| --- | --- | --- | --- | --- |
| `base` | Base freight | The rate card price for the zone, the service, and the billable weight | 4000 | shipped |
| `discount` | Contract discount | The customer's discount percentage of base freight, as a credit | 4010 | shipped |
| `fuel` | Fuel surcharge | A percentage of base freight after discount | 4100 | shipped |
| `residential` | Residential delivery | A fixed amount for delivery to a home address | 4110 | shipped |
| `oversize` | Oversize handling | A fixed amount when the longest side is over the belt limit | 4120 | shipped |
| `peak` | Peak season surcharge | A percentage of base freight before discount, in the peak season | 4130 | planned |

Every percentage is rounded half up to the cent, line by line. Amounts are
never rounded again after that.

## Billable weight and zone

The billable weight is the greater of the actual weight and the volumetric
weight, which is length × width × height in cubic centimetres divided by 5,000,
in kilograms. The zone comes from the first digits of the origin and
destination postcodes; the most specific row of `data/zones.csv` wins.

## Customers

- A walk-in or `standard` customer pays list price.
- A `contract` customer has a discount on base freight.
- A `flat` customer has a discount too, and pays neither the fuel surcharge
  nor the peak season surcharge: those follow the market, and a flat price
  does not.

## Parameters

The percentages, fixed amounts, thresholds, and season dates on this page are
set by the commercial team in `data/parameters.csv`. The current values:

| Owner | Parameter | Value |
| --- | --- | --- |
| `fuel` | `percent` | 6.5 |
| `residential` | `amount_cents` | 350 |
| `oversize` | `amount_cents` | 1500 |
| `oversize` | `longest_side_mm` | 1200 |
| `peak` | `percent` | 8 |
| `peak` | `first_day` | 11-15 |
| `peak` | `last_day` | 12-31 |

## Peak season surcharge

Status: planned. Finance has opened ledger account 4130 for it.

In the weeks before the holidays the network runs extra sorting shifts. The
peak season surcharge passes that on:

- It applies to a shipment whose **ship date** falls in the peak season. The
  season runs from `first_day` through `last_day`, both included, every year.
  With the current values that is 15 November through 31 December.
- The ship date decides, not the day the quote is made: a quote made on
  10 November for a parcel shipping on 16 November carries the surcharge, and
  a quote made on 31 December for a parcel shipping on 4 January does not.
- The amount is `percent` percent of base freight **before** the contract
  discount, rounded half up to the cent.
- `flat` customers do not pay it.
- It is its own line, kind `peak`, label `Peak season surcharge`, listed
  after `oversize`, and booked to ledger account 4130.

### Worked example

Noordzee Outdoor (contract, 10% discount) ships a 4.2 kg parcel of
400 × 300 × 150 mm from 1012 AB to a home address at 5611 EM, standard
service, on 8 December 2026.

| Line | Calculation | Amount |
| --- | --- | --- |
| Base freight | zone C, standard, up to 5 kg | 12.44 |
| Contract discount | 10% of 12.44 = 1.244 | −1.24 |
| Fuel surcharge | 6.5% of 11.20 = 0.728 | 0.73 |
| Residential delivery | fixed | 3.50 |
| Peak season surcharge | 8% of 12.44 = 0.9952 | 1.00 |
| **Total** | | **16.43** |

The same parcel shipped on 9 March 2026 has no peak line and costs 15.43.

Shipped by Maas Meubel (flat, 15% discount) on 8 December 2026 it has neither
a fuel line nor a peak line: 12.44 − 1.87 + 3.50 = 14.07.
