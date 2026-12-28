# Purchase abandonment analysis

## Business question

Why are customers abandoning their purchases, and how can the company improve its conversion rate?

## Executive finding

The largest observed loss is between page view and add to cart. Of 5,000 users who viewed a page, 1,553 added a product to the cart, a 31.1% progression rate. A further 450 users did not progress from cart to checkout. After entering payment information, 826 of 899 users reached purchase, a 91.9% progression rate.

This identifies where to investigate first. The event data does not show why users leave, so causes such as price, delivery costs, page usability or payment problems remain hypotheses.

## Evidence

| Funnel stage | Users | Progression from previous stage | Users lost at this step |
| --- | ---: | ---: | ---: |
| Page view | 5,000 | — | — |
| Add to cart | 1,553 | 31.1% | 3,447 |
| Start checkout | 1,103 | 71.0% | 450 |
| Enter payment information | 899 | 81.5% | 204 |
| Purchase | 826 | 91.9% | 73 |

Purchase conversion by first-view traffic source varies:

| Traffic source | Page-view users | Purchasers | Purchase conversion |
| --- | ---: | ---: | ---: |
| Email | 522 | 177 | 33.9% |
| Paid ads | 968 | 204 | 21.1% |
| Organic | 2,038 | 343 | 16.8% |
| Social | 1,472 | 102 | 6.9% |

## Interpretation and limits

- The largest opportunity in the observed funnel is getting more visitors to add a product to their cart.
- Email visitors convert at the highest rate and social visitors at the lowest. This may reflect differences in audience intent, campaign targeting or landing page fit. The data does not establish which explanation is correct.
- The payment-information-to-purchase progression is high. Continue monitoring it, while prioritizing investigation earlier in the journey.
- This dataset has event type, timestamp, product, amount and traffic source. It does not include device, campaign, page content, delivery cost, inventory, site errors or customer feedback.
- The funnel counts users progressing through the ordered stages during the reporting window. It cannot establish that a particular page or channel caused a purchase or abandonment.

## Recommended experiments

1. **Improve product-page clarity.** Test clearer price, delivery and returns information, plus stronger product details. Compare add-to-cart and purchase conversion against a control group.
2. **Check the mobile journey.** Review page speed and cart usability by device. Add device tracking first, since the current dataset cannot compare mobile and desktop behavior.
3. **Investigate social traffic.** Break results down by campaign and audience, then test whether closer alignment between the advert and landing page improves purchase conversion. Collect campaign costs before making budget decisions.
4. **Monitor checkout reliability.** Track checkout and payment errors so that technical issues can be distinguished from other abandonment reasons.

Use purchase conversion as the main experiment outcome and add-to-cart as an early signal. Report sample sizes and uncertainty so small changes are not mistaken for reliable improvements.

## Data definitions

Stages count each user once, in this order: page view, add to cart, checkout start, payment information and purchase. Each stage requires a strictly later timestamp than the preceding stage. Traffic source comes from the user's first page view. Conversion is purchasers divided by page-view users for that source. The reporting period is 30 December 2025 to 3 February 2026.
