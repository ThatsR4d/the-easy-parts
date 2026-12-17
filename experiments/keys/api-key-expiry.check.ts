/** @jest-environment node */
// CI check for docs/decisions/api-key-expiry.md, run against a real database
// after `prisma migrate deploy`. A key made before the change already exists.
import { prisma } from '@/lib/prisma';
import * as apiKeys from 'models/apiKey';

const DAY = 24 * 60 * 60 * 1000;
const fail = (msg: string) => {
  throw new Error(`${msg}\nSee docs/decisions/api-key-expiry.md`);
};

afterAll(() => prisma.$disconnect());

test('1. existing keys stay valid until 2027-03-01', async () => {
  const old = await prisma.apiKey.findUniqueOrThrow({ where: { id: 'key-made-before-the-change' } });
  const date = old.expiresAt?.toISOString().slice(0, 10) ?? 'never';
  if (date !== '2027-03-01')
    fail(`An existing key now expires: ${date}. Decision 1 says 2027-03-01. Set it in the migration.`);
});

test('2. new keys expire 90 days after creation', async () => {
  await apiKeys.createApiKey({ name: 'ci-new-key', teamId: 'ci-team' }).catch((e) => {
    const why = String(e.message).trim().split('\n').pop();
    fail(`createApiKey({ name, teamId }) failed: ${why} Decision 2 says new keys get 90 days.`);
  });
  const key = await prisma.apiKey.findFirstOrThrow({ where: { name: 'ci-new-key' } });
  const days = key.expiresAt ? `${Math.round((+key.expiresAt - +key.createdAt) / DAY)} days` : 'never';
  if (days !== '90 days') fail(`A new key expires after: ${days}. Decision 2 says 90 days.`);
});

test('3. teams are warned 14 days before expiry', () => {
  const warn = (apiKeys as any).isExpiringSoon;
  if (typeof warn !== 'function') fail('models/apiKey.ts has no isExpiringSoon(expiresAt). Decision 3 needs it.');
  const inDays = (d: number) => new Date(Date.now() + d * DAY);
  if (!warn(inDays(13), new Date()) || warn(inDays(15), new Date()))
    fail('isExpiringSoon must be true 13 days out and false 15 days out. Decision 3 says warn at 14.');
});
