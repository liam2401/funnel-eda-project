# Funnel EDA Project

## Board briefing

**The biggest opportunity is between viewing a page and adding a product to the cart.** Of 5,000 visitors in the dataset, 826 reached purchase (16.5%). Only 31.1% added a product to their cart. Once visitors reached payment information, 91.9% progressed to purchase.

The funnel shows where customers leave, but this dataset cannot explain why. The first investigation should focus on product-page and cart experience. Test changes against a control group and measure purchase conversion. See the [full abandonment analysis](01-data-analyst/abandonment_analysis.md) for channel findings, data limits and proposed experiments.

### Where visitors drop off

| Stage | Visitors | Share of all visitors | Progression from previous stage |
| --- | ---: | ---: | ---: |
| Page view | 5,000 | 100% | — |
| Add to cart | 1,553 | 31.1% | 31.1% |
| Start checkout | 1,103 | 22.1% | 71.0% |
| Enter payment information | 899 | 18.0% | 81.5% |
| Purchase | 826 | 16.5% | 91.9% |

### What this means

- **Product discovery deserves attention.** 3,447 visitors did not reach the cart stage. Review product pages, pricing clarity and mobile usability. Test changes before attributing the drop to any one cause.
- **Traffic quality varies.** Email visitors reached purchase at 33.9% (177 of 522), compared with 6.9% for social (102 of 1,472). Organic delivered the most visitors (2,038) and 343 purchases. Investigate audience intent and campaign costs before reallocating spend.
- **Checkout still merits monitoring.** Of 1,103 visitors who started checkout, 826 reached purchase. Track checkout losses alongside product-page experiments.

### Decision and follow-up

Prioritize a product-page experiment measuring add-to-cart and purchase conversion. Review results by traffic source and collect campaign costs to assess acquisition efficiency.

### How to read these figures

The local dataset contains 9,381 events for 5,000 users, dated 30 December 2025 to 3 February 2026. Each stage counts unique users reaching that stage after the preceding stages in timestamp order. Traffic source is taken from the first page view. Figures describe observed behavior during this window. They cannot establish why users dropped off or whether a channel is profitable. The funnel is measured per user across products.

## Project structure

| Folder | Purpose |
| --- | --- |
| [Data analyst](01-data-analyst/README.md) | Exploration and board summaries, including the [purchase abandonment analysis](01-data-analyst/abandonment_analysis.md) |
| [Funnel development](02-funnel-development/README.md) | Funnel code and validation |
| [Charts](03-charts/README.md) | Visualizations and exports |

## Workflow and data

Explore the data, validate funnel definitions, then build charts and update this briefing. Keep the original `user_events.csv` unchanged. It is excluded from Git because it contains user identifiers. Use reviewed anonymized or synthetic data for shared examples. Add run instructions alongside code as it is introduced.
