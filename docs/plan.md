# Build plan (11 to 20 December 2026)

This is just our plan in plain words. No code or database design is in this repo before 11 December 12:00 PM, as the rules say.

## Who uses it

- **Distributor / SR:** decides which shop gets how much, and which batch
- **Shopkeeper:** records sales, sees what's about to expire, reorders

## Rough architecture

```
Shopkeeper app (mobile web)        Distributor app (desktop web)
          \                                 /
           \                               /
            ---------  Backend API  --------
                           |
                 Database (shops, stock,
                 batches, sales, orders)
                           |
                 Risk model + delivery planner
                           |
                 Weather data (temperature by area)
```

Planned stack, might change:

- Frontend: the same HTML/CSS/JS from this mockup, wired to the API
- Backend: Python (FastAPI)
- Database: PostgreSQL
- Model: a small tabular model (gradient boosting) that predicts how much of a batch a shop can sell before its expiry date
- Bangla voice: speech-to-text, then our own logic turns the question into a query on the shop's data. The answer comes from the data, not from a chatbot guessing.

## The AI part, in simple terms

For every shop + product + batch we want one number: **the chance this stock won't sell before it expires.**

Things we plan to feed it:

- that shop's weekly sales of that product, and whether it's going up or down
- days left on the batch
- shop type (tin roof or pakka building, has a fridge or not)
- local temperature for the week, and load-shedding hours if we can get them
- whether the company takes expired stock back

Then the delivery planner uses those numbers to swap batches around: oldest batch to the shop that will sell it fastest. The "why" text on the overview screen comes from the features that pushed the risk up the most, so the distributor can actually see the reason and not just a percentage.

For the demo we'll use a realistic made-up dataset for around 30 shops in Chattogram, and say clearly that it's simulated.

## Day-by-day (rough)

| Day | Date | Main work |
|---|---|---|
| 1 | 11 Dec | Repo setup for the build round, backend skeleton, sign-in |
| 2 | 12 Dec | Shops, products, batches, stock |
| 3 | 13 Dec | Sales entry on the shopkeeper side, hisab tab |
| 4 | 14 Dec | Orders and deliveries for distributors |
| 5 | 15 Dec | Demo dataset, first version of the risk model |
| 6 | 16 Dec | Risk list + "why" on the overview screen |
| 7 | 17 Dec | Delivery planner (batch-to-shop suggestions) |
| 8 | 18 Dec | Expiry alerts and discount suggestions for shopkeepers |
| 9 | 19 Dec | Bangla voice questions, barcode scan |
| 10 | 20 Dec | Testing, bug fixes, deploy, README update |

Everyone on the team commits from their own GitHub account.

## Measuring the SDG 12.3 impact

What we'll report in the demo:

- value of stock that expired on shelves (taka per month), before vs after
- number of units flagged early and sold through with a discount
- returns the distributor had to take back
