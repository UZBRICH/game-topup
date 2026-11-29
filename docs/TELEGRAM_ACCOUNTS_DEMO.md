# Telegram accounts and demo wallet

This preview links a Telegram user to a Game Top-Up account only after the user explicitly
shares their own contact with the bot. The bot checks that Telegram marks the contact as
belonging to the sender. A phone number sent as ordinary text is never accepted as verification.

The Mini App account endpoint validates Telegram's signed initData with the configured
BOT_TOKEN, rejects stale signatures, and returns only the linked account status. The phone
number is not returned to the Mini App.

## Migration

Deploy this revision, then run alembic upgrade head against the configured PostgreSQL database.
The new telegram_identities table links one Telegram account and one verified phone number to
one existing users row.

## Demo wallet

The 50,000 UZS shown is illustrative UI credit only. It is not a ledger posting, payment,
deposit, withdrawable balance, or spendable funds. Do not enable real money movement in this
preview. Real wallet balances must be derived from balanced ledger entries and verified payment
provider events, not from a client-side value.

## Privacy

Collect phone numbers only after an explicit Telegram contact-share action. Restrict access to
the stored phone number, never log it, and publish an appropriate privacy notice before inviting
real users. Provide a deletion/support process before production use.
