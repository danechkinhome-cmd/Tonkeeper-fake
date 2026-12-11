import json
import os
import hashlib
import time

DB_FILE = "ton_wallets.json"

def init_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({"users": {}, "transactions": []}, f)

def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)

def create_wallet(username):
    db = load_db()
    if username in db["users"]:
        return db["users"][username]
    
    wallet_address = "UQ" + hashlib.md5(username.encode()).hexdigest()[:46].upper()
    
    db["users"][username] = {
        "address": wallet_address,
        "balances": {
            "TON": 0.0,
            "USDT": 0.0,
            "NOT": 0.0,
            "DOGS": 0.0
        }
    }
    save_db(db)
    return db["users"][username]

def get_balance(username):
    db = load_db()
    if username in db["users"]:
        return db["users"][username]["balances"]
    return None

def transfer(sender, receiver_address, amount, currency):
    db = load_db()
    
    if sender not in db["users"]:
        return {"error": "Отправитель не найден"}
    
    sender_data = db["users"][sender]
    if sender_data["balances"][currency] < amount:
        return {"error": "Недостаточно средств"}

    receiver = None
    for user, data in db["users"].items():
        if data["address"] == receiver_address:
            receiver = user
            break
            
    if not receiver:
        return {"error": "Кошелек получателя не найден в системе"}

    sender_data["balances"][currency] -= amount
    db["users"][receiver]["balances"][currency] += amount
    
    tx_hash = hashlib.sha256(f"{sender}{receiver}{amount}{time.time()}".encode()).hexdigest()
    
    db["transactions"].append({
        "hash": tx_hash,
        "from": sender,
        "to": receiver,
        "amount": amount,
        "currency": currency,
        "timestamp": time.time()
    })
    
    save_db(db)
    return {"success": True, "tx_hash": tx_hash}

def admin_set_balance(username, currency, amount):
    db = load_db()
    if username in db["users"]:
        db["users"][username]["balances"][currency] = amount
        save_db(db)
        return True
    return False

init_db()