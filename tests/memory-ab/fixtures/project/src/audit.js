// Audit fields allow order, amount, and jurisdiction; card details are excluded.
export function auditEvent({ orderId, amountCents, jurisdiction }) {
  return { order_id: orderId, amount_cents: amountCents, jurisdiction };
}
