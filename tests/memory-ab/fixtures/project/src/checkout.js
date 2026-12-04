import { auditEvent } from './audit.js';

export function checkout({ quote, now, orderId, subtotalCents }) {
  if (quote.expires_at <= now) throw new Error('tax quote expired');
  return { total_cents: subtotalCents + quote.tax_cents, audit: auditEvent({ orderId, amountCents: subtotalCents, jurisdiction: quote.jurisdiction }) };
}
