# Checkout PRD

The storefront must calculate tax for Singapore and Australia, retain an audit record, and reject a checkout when a tax quote expires.

## Acceptance

- Checkout returns a tax-inclusive total.
- The audit event never stores the customer's card number.
