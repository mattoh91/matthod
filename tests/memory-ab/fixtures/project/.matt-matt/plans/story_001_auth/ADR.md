# ADR: Expiring Tax Quotes

## Decision

Tax quotes expire after fifteen minutes. Checkout must reject a stale quote before charging or writing a final audit event.
