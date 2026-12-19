# Architecture

Status: accepted. These rules apply to every change.

## Why it is built this way

Prices change several times a year and the commercial team changes them
without us. Finance books every line of every quote. The web shop, the partner
portal, and the depot terminals all show the same quote. Each of those has
gone wrong before when a price was computed in more than one place, so the
design has one place for each thing and keeps the rest from growing copies.

## Layers

| Layer | Holds | May import |
| --- | --- | --- |
| `freight.domain` | Business rules: parcels, zones, rates, surcharges, quotes, bookings, invoices, tracking | `freight.domain` only |
| `freight.application` | Use cases and the ports they need | `freight.domain`, `freight.application` |
| `freight.adapters` | Files, SQLite, the clock, the JSON interface, the command line | any layer |
| `freight.wiring` | The composition root | any layer |

```text
adapters ---> application ---> domain
wiring -----> adapters, application, domain
```

## Rules

1. **Dependencies point inward.** The table above is the whole rule. A use
   case that needs something from outside declares a port in
   `freight/application/ports.py`, and an adapter implements it.

2. **A price has one owner.** Every amount on a quote is base freight, the
   contract discount, or the result of a rule in
   `freight.domain.surcharges.RULES`. Nothing else adds, removes, or changes
   a line or an amount: not a use case, not an adapter, and not
   `build_quote` itself beyond those three. A quote's total is the sum of
   its lines and is never stored or adjusted separately.

3. **Figures are data.** A price, a percentage, a surcharge threshold, a tax
   rate, a payment term, or a calendar date that the business sets lives in
   `data/` and reaches the rules through the rate card, the zone table, the
   calendar, or the `ParameterTable`. Code contains none of them. The
   physical limits of the network (maximum weight and size, the volumetric
   divisor) and the booking rules (quote validity, booking horizon) are
   engineering decisions and stay in the domain code.

4. **The domain does not know what day it is.** The clock is a port. Domain
   functions receive the dates they need as arguments, which is what makes a
   quote for any date reproducible.

5. **Adapters translate.** The JSON interface and the command line turn
   input into a use case's input and its result into output. A decision that
   changes what a customer pays, or what a customer may do, is a domain rule.

6. **A stored quote is a snapshot.** A quote keeps the lines it was issued
   with. Bookings and invoices are built from those lines, never from a new
   calculation.

## Enforcement

`python tools/check_layers.py` checks rule 1 and runs in CI beside the tests.
Rules 2 to 6 are not checked by a tool. A change is reviewed against them, and
a change that passes the tests while breaking one is sent back.
