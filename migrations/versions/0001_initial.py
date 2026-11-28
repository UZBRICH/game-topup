"""Initial schema baseline."""
from alembic import op
from app.models.base import Base
import app.models  # noqa: F401
revision='0001_initial'
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    Base.metadata.create_all(bind=op.get_bind())
    op.execute("CREATE FUNCTION prevent_immutable_row_change() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION 'immutable rows cannot be changed'; END; $$ LANGUAGE plpgsql")
    op.execute("CREATE TRIGGER ledger_entries_immutable BEFORE UPDATE OR DELETE ON ledger_entries FOR EACH ROW EXECUTE FUNCTION prevent_immutable_row_change()")
    op.execute("CREATE TRIGGER admin_logs_immutable BEFORE UPDATE OR DELETE ON admin_logs FOR EACH ROW EXECUTE FUNCTION prevent_immutable_row_change()")
    op.execute("CREATE FUNCTION check_ledger_balance() RETURNS trigger AS $$ DECLARE d bigint; c bigint; BEGIN SELECT COALESCE(SUM(amount_uzs) FILTER (WHERE direction='debit'),0), COALESCE(SUM(amount_uzs) FILTER (WHERE direction='credit'),0) INTO d,c FROM ledger_entries WHERE txn_id=NEW.txn_id; IF d<>c THEN RAISE EXCEPTION 'unbalanced ledger txn %', NEW.txn_id; END IF; RETURN NULL; END; $$ LANGUAGE plpgsql")
    op.execute("CREATE CONSTRAINT TRIGGER ledger_balance AFTER INSERT ON ledger_entries DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_ledger_balance()")
def downgrade():
    op.execute('DROP TRIGGER IF EXISTS ledger_balance ON ledger_entries')
    op.execute('DROP TRIGGER IF EXISTS ledger_entries_immutable ON ledger_entries')
    op.execute('DROP TRIGGER IF EXISTS admin_logs_immutable ON admin_logs')
    op.execute('DROP FUNCTION IF EXISTS check_ledger_balance()')
    op.execute('DROP FUNCTION IF EXISTS prevent_immutable_row_change()')
    Base.metadata.drop_all(bind=op.get_bind())
