from flask import Flask, request, jsonify, render_template, session, send_from_directory
from database import create_wallet, get_balance, transfer, admin_set_balance, load_db
from config import ADMIN_PASSWORD
import os

app = Flask(__name__)
app.secret_key = "tonkeeper_secret_key_123"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/manifest.json')
def manifest():
    return send_from_directory('templates', 'manifest.json')

@app.route('/sw.js')
def sw():
    return send_from_directory('templates', 'sw.js')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    if not username:
        return jsonify({"error": "Введите имя"}), 400
    
    wallet = create_wallet(username)
    session['username'] = username
    return jsonify({"success": True, "wallet": wallet})

@app.route('/api/balance')
def api_balance():
    username = session.get('username')
    if not username:
        return jsonify({"error": "Не авторизован"}), 401
    
    balances = get_balance(username)
    return jsonify({"balances": balances})

@app.route('/api/transfer', methods=['POST'])
def api_transfer():
    username = session.get('username')
    if not username:
        return jsonify({"error": "Не авторизован"}), 401

    data = request.json
    receiver = data.get('address')
    amount = float(data.get('amount', 0))
    currency = data.get('currency', 'TON')

    result = transfer(username, receiver, amount, currency)
    return jsonify(result)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['is_admin'] = True
            return "Админка активирована. <a href='/admin/panel'>Перейти в панель</a>"
        return "Неверный пароль", 403
    return '''
        <form method="POST" style="text-align:center; margin-top:50px; font-family:sans-serif;">
            <h2>Секретная админ-панель</h2>
            <input type="password" name="password" placeholder="Пароль" style="padding:10px; border-radius:5px; border:1px solid #ccc;">
            <button type="submit" style="padding:10px; background:#0098EA; color:#fff; border:none; border-radius:5px;">Войти</button>
        </form>
    '''

@app.route('/admin/panel', methods=['GET', 'POST'])
def admin_panel():
    if not session.get('is_admin'):
        return "Доступ запрещен", 403

    if request.method == 'POST':
        username = request.form.get('username')
        currency = request.form.get('currency')
        amount = float(request.form.get('amount'))
        admin_set_balance(username, currency, amount)
        return "Баланс изменен. <a href='/admin/panel'>Назад</a>"

    db = load_db()
    users_html = "<ul>"
    for user, data in db["users"].items():
        users_html += f"<li>{user} ({data['address']}) - TON: {data['balances']['TON']}, USDT: {data['balances']['USDT']}</li>"
    users_html += "</ul>"

    return f'''
        <div style="font-family:sans-serif; padding:20px;">
            <h2>Управление балансами</h2>
            <form method="POST">
                <input type="text" name="username" placeholder="Имя пользователя">
                <select name="currency">
                    <option value="TON">TON</option>
                    <option value="USDT">USDT</option>
                    <option value="NOT">NOT</option>
                    <option value="DOGS">DOGS</option>
                </select>
                <input type="number" step="0.01" name="amount" placeholder="Новый баланс">
                <button type="submit">Установить</button>
            </form>
            <h3>Все пользователи:</h3>
            {users_html}
        </div>
    '''

if __name__ == '__main__':
    app.run(port=8080, debug=True)