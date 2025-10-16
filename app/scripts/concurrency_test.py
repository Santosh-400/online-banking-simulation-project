# app/scripts/concurrency_test.py
import argparse
import threading
from decimal import Decimal
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Account, Transaction

def withdraw_once(account_id: int, amount: Decimal):
    try:
        with SessionLocal.begin() as s:
            # lock the row so competing threads serialize
            acct = s.execute(
                select(Account).where(Account.id == account_id).with_for_update()
            ).scalar_one_or_none()
            if not acct:
                print(f"[Thread] Account {account_id} not found")
                return
            if acct.balance < amount:
                print(f"[Thread] Insufficient funds (bal={acct.balance}, want={amount})")
                return
            acct.balance = acct.balance - amount
            s.add(Transaction(
                account_id=acct.id,
                type="withdraw",
                amount=amount,
                balance_after=acct.balance,
                note="concurrency demo"
            ))
            print(f"[Thread] Success. New balance={acct.balance}")
    except Exception as e:
        print(f"[Thread] Error: {e}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--account-id", type=int, required=True)
    p.add_argument("--threads", type=int, default=2)
    p.add_argument("--withdraw", type=Decimal, required=True)
    args = p.parse_args()

    threads = []
    for _ in range(args.threads):
        t = threading.Thread(target=withdraw_once, args=(args.account_id, args.withdraw))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()

if __name__ == "__main__":
    main()
