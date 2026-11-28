"""Own payments ledger: orders, journals and postings in integer paise (spec §8.16, ADR-022).

Rows are append-only. A deferred constraint trigger checks at commit that every journal
has at least two postings summing to zero (RULE-LG1), so the database refuses an
unbalanced journal even if application code has a bug. Row-level security lets only the
order's buyer and seller units see or write its rows.

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-28
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

APP_ROLE = "handel_app"
TABLES = ("money.ledger_order", "money.ledger_journal", "money.ledger_posting")

UPGRADE = [
    "CREATE SCHEMA IF NOT EXISTS money",
    """
    CREATE TABLE money.ledger_order (
        order_id text PRIMARY KEY,
        buyer_unit_id text NOT NULL,
        seller_unit_id text NOT NULL,
        mode text NOT NULL CHECK (mode IN ('direct', 'simulator', 'partner')),
        partner_ref text,
        total_paise bigint NOT NULL CHECK (total_paise > 0),
        created_at timestamptz NOT NULL DEFAULT now()
    )
    """,
    """
    CREATE TABLE money.ledger_journal (
        order_id text NOT NULL REFERENCES money.ledger_order(order_id),
        id text NOT NULL,
        seq bigserial NOT NULL,
        kind text NOT NULL CHECK (kind IN ('place', 'cancel', 'hold', 'direct_payment',
                                           'release', 'refund', 'fee_invoice')),
        reference text,
        buyer_unit_id text NOT NULL,
        seller_unit_id text NOT NULL,
        created_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY (order_id, id)
    )
    """,
    """
    CREATE TABLE money.ledger_posting (
        order_id text NOT NULL,
        journal_id text NOT NULL,
        n smallint NOT NULL,
        account text NOT NULL CHECK (account IN ('order', 'buyer_due', 'held', 'direct_paid',
                                                 'seller_released', 'fee', 'seller_fee_due',
                                                 'buyer_refunded')),
        amount_paise bigint NOT NULL CHECK (amount_paise <> 0),
        buyer_unit_id text NOT NULL,
        seller_unit_id text NOT NULL,
        PRIMARY KEY (order_id, journal_id, n),
        FOREIGN KEY (order_id, journal_id) REFERENCES money.ledger_journal(order_id, id)
    )
    """,
    """
    CREATE FUNCTION money.ledger_is_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        RAISE EXCEPTION 'the ledger is append-only (RULE-LG2): % on %', TG_OP, TG_TABLE_NAME;
    END $$
    """,
    """
    CREATE FUNCTION money.journal_is_balanced() RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE total bigint; postings int;
    BEGIN
        SELECT coalesce(sum(amount_paise), 0), count(*) INTO total, postings
          FROM money.ledger_posting
         WHERE order_id = NEW.order_id AND journal_id = NEW.id;
        IF postings < 2 OR total <> 0 THEN
            RAISE EXCEPTION 'journal % of order % is unbalanced (RULE-LG1): % postings, sum %',
                NEW.id, NEW.order_id, postings, total;
        END IF;
        RETURN NULL;
    END $$
    """,
    """
    CREATE CONSTRAINT TRIGGER journal_balanced AFTER INSERT ON money.ledger_journal
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION money.journal_is_balanced()
    """,
    *[
        f"""
        CREATE TRIGGER append_only BEFORE UPDATE OR DELETE ON {table}
            FOR EACH ROW EXECUTE FUNCTION money.ledger_is_append_only()
        """
        for table in TABLES
    ],
    f"GRANT USAGE ON SCHEMA money TO {APP_ROLE}",
    f"GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA money TO {APP_ROLE}",
    f"GRANT USAGE ON ALL SEQUENCES IN SCHEMA money TO {APP_ROLE}",
    *[
        statement
        for table in TABLES
        for statement in (
            f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY",
            f"""
            CREATE POLICY order_parties ON {table}
                USING (current_setting('app.unit_id', true) IN (buyer_unit_id, seller_unit_id))
                WITH CHECK (current_setting('app.unit_id', true) IN (buyer_unit_id, seller_unit_id))
            """,
        )
    ],
]

DOWNGRADE = [
    "DROP TABLE money.ledger_posting, money.ledger_journal, money.ledger_order",
    "DROP FUNCTION money.journal_is_balanced()",
    "DROP FUNCTION money.ledger_is_append_only()",
    f"REVOKE USAGE ON SCHEMA money FROM {APP_ROLE}",
    "DROP SCHEMA money",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
