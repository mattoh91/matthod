import assert from 'node:assert/strict';
import { checkout } from '../src/checkout.js';

// Regression test: checkout rejects an expired tax quote.
assert.throws(() => checkout({ quote: { expires_at: 1 }, now: 1 }), /expired/);
