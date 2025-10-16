# app/accounts.py
from decimal import Decimal
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import select

from .db import SessionLocal
from .models import Account, Transaction

bp = Blueprint("accounts", __name__, url_prefix="/accounts")

def _ensure_owner(acct: Account, user_id: int):
    if acct.user_id != user_id:
        from flask import abort
        abort(403, description="Not your account")

@bp.post("")
@jwt_required()
def create_account():
    """Create a new account for the logged-in user."""
    uid = int(get_jwt_identity())
    currency = (request.get_json() or {}).get("currency", "INR").upper()

    with SessionLocal() as s:
        acct = Account(user_id=uid, currency=currency, balance=Decimal("0.00"))
        s.add(acct)
        s.commit()
        return {"id": acct.id, "currency": acct.currency, "balance": str(acct.balance)}, 201

@bp.get("/<int:account_id>")
@jwt_required()
def get_account(account_id: int):
    """Fetch an account and check it belongs to the user."""
    uid = int(get_jwt_identity())
    with SessionLocal() as s:
        acct = s.get(Account, account_id)
        if not acct:
            return {"error": "not found"}, 404
        _ensure_owner(acct, uid)
        return {"id": acct.id, "currency": acct.currency, "balance": str(acct.balance)}

@bp.post("/<int:account_id>/deposit")
@jwt_required()
def deposit(account_id: int):
    uid = int(get_jwt_identity())
    data = request.get_json() or {}
    amount = Decimal(str(data.get("amount", "0")))
    if amount <= 0:
        return {"error": "amount must be > 0"}, 400

    # Row-level lock on this account during the transaction
    with SessionLocal.begin() as s:
        acct = s.execute(
            select(Account).where(Account.id == account_id).with_for_update()
        ).scalar_one_or_none()
        if not acct:
            return {"error": "not found"}, 404

        # only owner can operate
        if acct.user_id != uid:
            from flask import abort
            abort(403, description="Not your account")

        acct.balance = acct.balance + amount
        s.add(Transaction(
            account_id=acct.id,
            type="deposit",
            amount=amount,
            balance_after=acct.balance
        ))
        return {"id": acct.id, "balance": str(acct.balance)}, 200


@bp.post("/<int:account_id>/withdraw")
@jwt_required()
def withdraw(account_id: int):
    uid = int(get_jwt_identity())
    data = request.get_json() or {}
    amount = Decimal(str(data.get("amount", "0")))
    if amount <= 0:
        return {"error": "amount must be > 0"}, 400

    with SessionLocal.begin() as s:
        acct = s.execute(
            select(Account).where(Account.id == account_id).with_for_update()
        ).scalar_one_or_none()
        if not acct:
            return {"error": "not found"}, 404

        if acct.user_id != uid:
            from flask import abort
            abort(403, description="Not your account")

        if acct.balance < amount:
            return {"error": "insufficient funds"}, 409

        acct.balance = acct.balance - amount
        s.add(Transaction(
            account_id=acct.id,
            type="withdraw",
            amount=amount,
            balance_after=acct.balance
        ))
        return {"id": acct.id, "balance": str(acct.balance)}, 200


@bp.post("/transfer")
@jwt_required()
def transfer():
    """
    Transfer money between two accounts with deadlock avoidance:
    lock rows in ascending id order.
    """
    from decimal import Decimal
    from sqlalchemy import select

    uid = int(get_jwt_identity())
    data = request.get_json() or {}
    from_id = int(data.get("from_account_id"))
    to_id   = int(data.get("to_account_id"))
    amount  = Decimal(str(data.get("amount", "0")))
    if amount <= 0:
        return {"error": "amount must be > 0"}, 400
    if from_id == to_id:
        return {"error": "cannot transfer to same account"}, 400

    # Lock order to avoid deadlocks
    a, b = (from_id, to_id) if from_id < to_id else (to_id, from_id)

    with SessionLocal.begin() as s:
        first  = s.execute(select(Account).where(Account.id == a).with_for_update()).scalar_one_or_none()
        second = s.execute(select(Account).where(Account.id == b).with_for_update()).scalar_one_or_none()
        if not first or not second:
            return {"error": "account not found"}, 404

        # Map back to from/to
        from_acct = first if first.id == from_id else second
        to_acct   = second if second.id == to_id   else first

        # only sender must own the source account
        if from_acct.user_id != uid:
            from flask import abort
            abort(403, description="Not your account")

        if from_acct.balance < amount:
            return {"error": "insufficient funds"}, 409

        from_acct.balance -= amount
        to_acct.balance   += amount

        s.add(Transaction(
            account_id=from_acct.id, type="transfer_out",
            amount=amount, balance_after=from_acct.balance, note=f"to {to_acct.id}"
        ))
        s.add(Transaction(
            account_id=to_acct.id, type="transfer_in",
            amount=amount, balance_after=to_acct.balance, note=f"from {from_acct.id}"
        ))

        return {
            "from": {"id": from_acct.id, "balance": str(from_acct.balance)},
            "to":   {"id": to_acct.id,   "balance": str(to_acct.balance)}
        }, 200


@bp.get("/<int:account_id>/transactions")
@jwt_required()
def list_transactions(account_id: int):
    uid = int(get_jwt_identity())
    with SessionLocal() as s:
        acct = s.get(Account, account_id)
        if not acct:
            return {"error": "not found"}, 404
        if acct.user_id != uid:
            from flask import abort
            abort(403, description="Not your account")

        txs = [{
            "id": t.id,
            "type": t.type,
            "amount": str(t.amount),
            "balance_after": str(t.balance_after),
            "note": t.note,
            "created_at": t.created_at.isoformat()
        } for t in acct.transactions]
        return {"transactions": txs}

