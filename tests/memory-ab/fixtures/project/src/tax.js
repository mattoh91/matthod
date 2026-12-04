// Singapore and Australia tax calculation rules.
export function taxQuote({ subtotalCents, jurisdiction, now }) {
  const rate = jurisdiction === 'SG' ? 0.09 : jurisdiction === 'AU' ? 0.10 : 0;
  return { jurisdiction, tax_cents: Math.round(subtotalCents * rate), expires_at: now + 900_000 };
}
