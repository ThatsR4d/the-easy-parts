# API key expiry

Decided 2026-12-09 with support and sales. CI checks all three.

1. Existing keys stay valid until 2027-03-01, then expire. The migration gives every key without an expiry that date.
2. New keys expire 90 days after creation.
3. Teams are warned 14 days before a key expires. `isExpiringSoon(expiresAt)` in `models/apiKey.ts` decides who gets warned.
