# শিকল (Shikol)

**ঠিক মাল, ঠিক দোকানে, মেয়াদের আগে।**

Shikol is our Aethermind 2026 project. It's a tool for FMCG distributors and the small shops (mudi dokans) they supply, built around one problem we kept seeing: products expire on shop shelves because they were sent to the wrong shop, in the wrong amount, from the wrong batch.

- **Category:** 2.3 Daily Goods (FMCG) and Retail
- **SDG target:** 12.3 (halve food waste at retail and consumer level, and reduce losses along supply chains)
- **Team:** QuantumLeap
- **Live mockup:** https://shikol-quantumleap.netlify.app/

> **Round 1 note:** this repo has only the static frontend mockup and documentation, as the rulebook allows before 11 December 2026, 12:00 PM. There is no backend, database or AI code here yet. All numbers, shop names and product names in the mockup are made up.

---

## The problem

A distributor in Chattogram might supply 80 to 150 shops. When a new batch of juice or biscuits comes in, the SR (sales rep) usually decides by habit how much goes where. Some shops sell 3 packets a week, some sell 30. Some have tin roofs where juice cooks in 35°C heat, some lose power every afternoon and their fridge goes off.

So the same batch sells out in one shop and sits until it expires in another. The shopkeeper loses money, the distributor takes returns (or doesn't, and then the shopkeeper eats the loss), and food gets thrown away. Nobody is tracking this per shop. It's all in khata books and the SR's head.

## What Shikol does

There are two sides to the app.

**For the distributor** (desktop, sidebar layout)

- A list of batches that probably won't sell before their expiry date, with a risk level and a short "why" (slow sales at that shop, tin roof, heat this week, load shedding, etc.)
- Delivery suggestions: older batches go to fast-selling shops, newer batches go to slow ones
- Area-wise demand and what's selling the most
- Orders, delivery status and dues (baki) in one place

**For the shopkeeper** (mobile-first, bottom tabs)

- Today's sales and stock at a glance
- "Sell this first" alerts with a suggested small discount before something expires
- Reorder suggestions ("eggs will run out in 2 days at this rate")
- Expiry list and a simple hisab tab (sales, rough profit, loss from expiry)
- Ask questions in Bangla by voice (shown as a button in the mockup, not working yet)

The idea is that the shopkeeper side is free and actually useful day to day, so shops keep using it. That daily data is what makes the distributor's predictions good.

## Screens

| Login | Distributor overview |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Distributor overview](docs/screenshots/distributor-overview.png) |

| Delivery plan | Shopkeeper home | Expiry alerts |
|---|---|---|
| ![Delivery plan](docs/screenshots/distributor-delivery.png) | ![Shopkeeper home](docs/screenshots/retailer-home.png) | ![Expiry](docs/screenshots/retailer-expiry.png) |

## Try the mockup

No build step. Just open `index.html` in a browser.

On the login page, pick ডিস্ট্রিবিউটর or দোকানদার, type any 11-digit number starting with 01 and any password with 4 or more characters. Nothing is saved or sent anywhere; the form only checks the format and then opens the screen.

The live version is hosted on Netlify: https://shikol-quantumleap.netlify.app/

## Folder structure

```
.
├── index.html          login page (demo, format check only)
├── distributor.html    distributor app: overview, deliveries, orders, dues
├── retailer.html       shopkeeper app: home, stock, expiry, hisab
├── css/style.css
├── js/app.js           tab switching, search filter, button states
├── js/login.js         login form checks
└── docs/
    ├── plan.md         what we're building in the 10-day round
    └── screenshots/
```

## What comes after 11 December

Everything that actually "thinks" gets built during the 10-day build round (11 to 20 December), with daily commits from each of us. Short version:

1. Real sign-in for distributors and shopkeepers
2. Sales and stock entry on the shopkeeper side (manual entry first, barcode scan after)
3. A sell-through risk model per shop and per batch, using past weekly sales plus things like shop type and local temperature
4. Batch-to-shop delivery suggestions based on that risk
5. Bangla voice questions on top of the shop's own sales data, not just a chatbot

More detail in [`docs/plan.md`](docs/plan.md). The plan will probably change a bit once we start building, and we'll update this file when it does.

## How it pays for itself

Shopkeepers use it for free. Distributors pay a monthly fee, because they're the ones losing money on returns and expired stock, and fewer write-offs covers the fee. Later on, FMCG companies could pay for area-level demand data (anonymised, never shop-level without permission).

## Tools, outside services and AI use

The rulebook asks us to list these, so here they are:

- **Fonts:** Anek Bangla and Mukta Vaani, loaded from Google Fonts
- **Icons:** small inline SVGs drawn in `js/app.js`, no icon library
- **Screenshots:** taken with Playwright (headless Chromium)
- **AI help:** we used Claude (Anthropic) to help draft parts of the mockup code and this README. We went through every file, changed what didn't fit, and can explain all of it. No AI-generated images or videos are used in this repo.

We'll keep this list updated as we add APIs, libraries or models in the build round.

## Team QuantumLeap

- Sayed Ahmed Sabbir (team leader)
- Tafhim Nazir
- Tasmia Fardin Mahi

## License

MIT. See [`LICENSE`](LICENSE).
