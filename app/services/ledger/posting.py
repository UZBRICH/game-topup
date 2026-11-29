import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.errors import DomainError
from app.models.entities import LedgerEntry
ALLOWED_ACCOUNTS={'provider_clearing','bank','promo_discount','revenue_gross','supplier_cost','supplier_payable','refunds','customer_receivable'}
async def post_transaction(session:AsyncSession,*,reference_type:str,reference_id:uuid.UUID,debit_account:str,credit_account:str,amount_uzs:int)->uuid.UUID:
    if amount_uzs<=0: raise DomainError('invalid_amount','Ledger amount must be positive')
    if debit_account not in ALLOWED_ACCOUNTS or credit_account not in ALLOWED_ACCOUNTS or debit_account==credit_account: raise DomainError('invalid_account','Invalid ledger account pair')
    txn_id=uuid.uuid4(); common={'txn_id':txn_id,'amount_uzs':amount_uzs,'currency':'UZS','ref_type':reference_type,'ref_id':reference_id}
    session.add_all([LedgerEntry(**common,account=debit_account,direction='debit'),LedgerEntry(**common,account=credit_account,direction='credit')])
    await session.flush()
    return txn_id
