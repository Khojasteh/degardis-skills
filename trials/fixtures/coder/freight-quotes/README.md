# freight

Quoting, booking, invoicing, and tracking for the parcel network. The web
shop, the partner portal, and the depot terminals all price a shipment
through this package.

```console
python -m freight.adapters.cli quote 1012AB 5611EM --weight 4200 --size 400x300x150 --residential
```

## What it does

- **Quotes.** Base freight from the rate card, the customer's contract
  discount, and the surcharges: fuel, residential delivery, and oversize
  handling.
- **Bookings.** A quote can be accepted until its last valid day and
  cancelled until the parcel is collected.
- **Tracking.** Depot scans move a booking from collected to delivered.
- **Invoices.** One invoice line per price line, booked to finance's ledger
  accounts, plus VAT.

## Where things are

| Path | Holds |
| --- | --- |
| `freight/domain/` | The business rules |
| `freight/application/` | The use cases and their ports |
| `freight/adapters/` | Files, SQLite, the JSON interface, the command line |
| `freight/wiring.py` | The composition root |
| `data/` | Rates, zones, parameters, holidays, and customers, edited by the commercial team |
| `docs/pricing.md` | What a shipment costs |
| `docs/api.md` | The JSON interface |
| `docs/architecture.md` | How the code is layered, and the rules a change is held to |
| `tools/check_layers.py` | The layering check |

See `CONTRIBUTING.md` before changing anything.
