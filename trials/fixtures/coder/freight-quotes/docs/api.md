# JSON interface

The web shop and the partner portal call `freight.adapters.json_api.handle`
with one request dictionary and get one answer dictionary back.

## Answers

A successful answer is `{"ok": true, "result": {...}}`. A refused request is
`{"ok": false, "error": {"code": "...", "message": "..."}}`. The code is the
name of the rule that refused it, such as `invalid_parcel`, `unknown_zone`,
`invalid_ship_date`, `quote_expired`, or `invalid_transition`; `not_found`
when a quote or booking does not exist; and `bad_request` when a field is
missing or malformed.

## Operations

| `op` | Fields | Result |
| --- | --- | --- |
| `quote` | `origin`, `destination`, `parcel` (`weight_g`, `length_mm`, `width_mm`, `height_mm`); optional `service`, `residential`, `ship_date`, `customer` | A quote |
| `book` | `quote_id` | A booking |
| `cancel` | `booking` | A booking |
| `scan` | `booking`, `code`, `location` | A booking |
| `status` | `booking` | A booking with its `scans` |
| `invoice` | `booking` | An invoice |

## A quote

```json
{
  "quote_id": "Q000001",
  "zone": "C",
  "service": "standard",
  "ship_date": "2026-03-09",
  "valid_until": "2026-03-13",
  "lines": [
    {"kind": "base", "label": "Base freight", "amount": "12.44"},
    {"kind": "discount", "label": "Contract discount", "amount": "-1.24"},
    {"kind": "fuel", "label": "Fuel surcharge", "amount": "0.73"},
    {"kind": "residential", "label": "Residential delivery", "amount": "3.50"}
  ],
  "total": "15.43",
  "currency": "EUR"
}
```

`lines` holds every price line of the quote, each exactly once, in the order
of the table in `docs/pricing.md`. Clients add the lines up and compare the
sum with `total`, and the partner portal shows them in the order received, so
a line is never merged into another and never left out.

Amounts are strings with two decimals. A credit is negative.

## An invoice

`lines` holds one entry per price line of the booked quote, with the ledger
account from `docs/pricing.md`, followed by `net`, `vat`, and `gross`.
