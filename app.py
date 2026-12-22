import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from flask import Blueprint, Flask, abort, g, jsonify, redirect, render_template as view, request, session
from werkzeug.security import check_password_hash, generate_password_hash
from gateway import simulate

app = Flask(__name__)
# Chave documentada no README; pode ser trocada sem mudar código (compose repassa PARTNER_API_KEY).
PARTNER_API_KEY = os.environ.get('PARTNER_API_KEY') or 'parceiro-local-08'
app.config.update(SESSION_COOKIE_SAMESITE="Lax")


def connect():
    db = sqlite3.connect(os.environ["DB"], timeout=15, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


@contextmanager
def transaction():
    with g.db:
        g.db.execute("BEGIN IMMEDIATE")
        yield g.db.execute


def seed():
    db = connect()
    with open("schema.sql", encoding="utf8") as schema:
        db.executescript(schema.read())
    db.execute("INSERT OR IGNORE INTO config VALUES (1,?)", (secrets.token_hex(32),))
    app.secret_key = db.execute("SELECT secret FROM config").fetchone()[0]
    for prefix, role in [('a','org'), ('b','org'), ('p','buyer')]:
        email = prefix + '@example.com'
        if not db.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            db.execute("INSERT OR IGNORE INTO users VALUES (?,?,?,?)",
                       (email, prefix.upper(), generate_password_hash("Catraca!08"), role))
    db.close()


seed()


@app.before_request
def start():
    g.db = connect()
    g.user = g.db.execute("SELECT * FROM users WHERE email=?", (session.get("email"),)).fetchone()
    if request.method == 'POST' and not request.path.startswith('/api/'):
        if request.headers.get("Sec-Fetch-Site") == "cross-site":
            abort(403)


@app.teardown_request
def close(error):
    if 'db' in g:
        g.db.close()


def require(role):
    if not g.user or g.user['role'] != role:
        abort(403)
    return g.user["email"]


def valid_email(email):
    return isinstance(email, str) and re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email)


@app.route('/conta', methods=['GET','POST'])
@app.route('/entrar', methods=['GET','POST'])
def login():
    register = request.path == '/conta'
    if request.method == 'GET':
        return view('login.html', register=register)
    data = request.form
    email, password = data['email'].strip().lower(), data['password']
    if register:
        name = data['name'].strip()
        if not name or not password or not valid_email(email):
            abort(422)
        try:
            g.db.execute("INSERT INTO users VALUES (?,?,?,'buyer')",
                         (email, name, generate_password_hash(password)))
        except sqlite3.IntegrityError:
            return view('login.html', register=True, error='E-mail já cadastrado'), 409
    user = g.db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not user or not check_password_hash(user['password'], password):
        return view('login.html', error='Confira seu e-mail e sua senha'), 401
    session.clear()
    session['email'] = email
    return redirect('/gestao' if user['role']=='org' else '/')


@app.post('/sair')
def logout():
    session.clear()
    return redirect('/')


@app.get('/')
def home():
    return view('home.html', events=published())


def published():
    return g.db.execute("SELECT * FROM agenda WHERE state='published' ORDER BY startsAt").fetchall()


@app.template_filter()
def reais(cents):
    return f"R$ {cents//100},{cents%100:02d}"


@app.get('/gestao')
def manage():
    return view('manage.html', events=g.db.execute(
        "SELECT * FROM agenda WHERE owner=? ORDER BY startsAt", (require('org'),)))


def owned(id):
    event = g.db.execute("SELECT * FROM agenda WHERE id=? AND owner=?", (id,require('org'))).fetchone()
    return event or abort(404)


def fields(occupied=0):
    from datetime import datetime
    from decimal import Decimal
    f = request.form
    name, venue = f['name'].strip(), f['venue'].strip()
    try:
        date = datetime.strptime(f['startsAt'], '%Y-%m-%dT%H:%M').isoformat() + '-03:00'
        capacity = int(f['capacity'])
        price = f['price'].replace(',', '.')
        if not re.fullmatch(r'[0-9]{1,10}(\.[0-9]{1,2})?', price):
            raise ValueError
        cents = int(Decimal(price)*100)
    except ValueError:
        abort(422, 'Revise os campos do evento.')
    if datetime.fromisoformat(date).timestamp() <= datetime.now().timestamp():
        abort(422, 'Escolha uma data futura.')
    if capacity < occupied:
        abort(422, 'Lotação menor que as vagas ocupadas.')
    if not name or not venue or cents < 1 or not 1 <= capacity <= 2147483647:
        abort(422, 'Informe nome, local, preço e lotação positivos.')
    return name,date,venue,capacity,cents


@app.post('/gestao')
def create():
    id = secrets.token_hex(12)
    g.db.execute("INSERT INTO events(id,owner,name,startsAt,venue,capacity,priceCents) VALUES(?,?,?,?,?,?,?)",
                 (id, require('org'), *fields()))
    return redirect('/gestao/'+id)


@app.post('/gestao/<id>/cancelar')
def cancel(id):
    with transaction() as run:
        if owned(id)['state'] != 'published':
            abort(409)
        run("UPDATE events SET state='cancelled' WHERE id=?", (id,))
        run("""UPDATE tickets SET status=CASE status WHEN 'pending' THEN 'cancelled'
               ELSE 'refunded' END WHERE eventId=? AND status IN ('pending','confirmed')""",(id,))
    return redirect('/gestao/'+id)


@app.post('/gestao/<id>/entrada')
def checkin(id):
    from flask import flash
    with transaction() as run:
        e = owned(id)
        code = request.form['code'].strip().upper()
        t = run("SELECT * FROM tickets WHERE eventId=? AND code=?", (id,code)).fetchone()
        if not t:
            msg = 'Ingresso inválido para este evento'
        elif e['state']=='cancelled':
            msg = 'Evento cancelado'
        elif t['status']!='confirmed':
            msg = 'Ingresso não confirmado'
        elif t['checkedIn']:
            msg = 'Ingresso já utilizado'
        else:
            run("UPDATE tickets SET checkedIn=1 WHERE id=?", (t['id'],))
            msg = 'Entrada liberada'
    flash(msg, id)
    return redirect('/gestao/'+id)


@app.route('/gestao/<id>',methods=['GET','POST'])
def event_page(id):
    if request.method=='GET':
        with g.db:
            g.db.execute("BEGIN")
            e = owned(id)
            stats = g.db.execute("""SELECT count(*) FILTER(WHERE status='confirmed') confirmed,
                     count(*) FILTER(WHERE status='pending') pending,
                     count(*) FILTER(WHERE status='confirmed' AND checkedIn) used,
                     coalesce(sum(paid) FILTER(WHERE status='confirmed'),0) revenue,
                     count(*) FILTER(WHERE status='refunded') refunded
                     FROM tickets WHERE eventId=?""",(id,)).fetchone()
            return view('event.html', e=e, stats=stats)
    with transaction() as run:
        e = owned(id)
        if e['state']=='cancelled':
            abort(409)
        if request.form.get('action')=='publish':
            run("UPDATE events SET state='published' WHERE id=?", (id,))
        else:
            run("UPDATE events SET name=?,startsAt=?,venue=?,capacity=?,priceCents=? WHERE id=?",
                (*fields(e['occupied']),id))
    return redirect(request.path)

def valid_card(card):
    return isinstance(card, str) and re.fullmatch('[0-9]{16}', card)


def reserve(id, email, card, account=None):
    if not valid_card(card):
        return None, 'invalid_request'
    with transaction() as run:
        e = run("SELECT * FROM agenda WHERE id=? AND state='published'", (id,)).fetchone()
        if not e:
            return None, 'event_not_available'
        if not e['availableSeats']:
            return None, 'sold_out'
        delay, decision = simulate(card)
        due = time.time() + delay
        ticket = dict(ticketId=secrets.token_hex(12),code=secrets.token_hex(6).upper(),status='pending')
        run("""INSERT INTO tickets(id,eventId,buyer,account,code,paid,due,decision)
               VALUES (?,?,?,?,?,?,?,?)""",
            (ticket['ticketId'],id,email,account,ticket['code'],e['priceCents'],due,decision))
        return ticket, None


@app.post('/comprar/<id>')
def purchase(id):
    email = require('buyer')
    _, error = reserve(id,email,request.form.get('cardNumber'),email)
    if error:
        message, status = {'invalid_request':('Use 16 dígitos.',422),
                           'sold_out':('Ingressos esgotados',409),
                           'event_not_available':('Evento indisponível',404)}[error]
        return view('home.html',events=published(),error=message), status
    return redirect('/ingressos')


@app.get('/ingressos')
def tickets():
    items = g.db.execute("""SELECT t.*, e.name FROM tickets t JOIN events e ON e.id=t.eventId
                            WHERE account=? ORDER BY t.rowid DESC""",(require('buyer'),))
    return view('tickets.html', items=items, labels=dict(pending='pendente',confirmed='confirmado',
                declined='recusado',cancelled='cancelado',refunded='estornado'))

partner = Blueprint('partner', __name__, url_prefix='/api/partner')


@partner.before_request
def authorize():
    if not secrets.compare_digest(request.headers.get('X-Api-Key', '').encode(), PARTNER_API_KEY.encode()):
        return {'error':'unauthorized'}, 401


@partner.get('/events')
def catalog():
    keys = ('id','name','startsAt','priceCents','availableSeats')
    return jsonify([{key:e[key] for key in keys} for e in published()])


@partner.post('/events/<id>/purchases')
def external_sale(id):
    # force=True: o corpo é lido como JSON mesmo sem Content-Type (ex.: curl -d sem -H).
    data = request.get_json(force=True, silent=True)
    if not isinstance(data,dict) or not valid_email(data.get('buyerEmail')):
        return {'error':'invalid_request'},422
    ticket, error = reserve(id,data['buyerEmail'],data.get('cardNumber'))
    if error:
        return {'error':error}, {'invalid_request':422,'event_not_available':404,'sold_out':409}[error]
    return ticket,202


@partner.get('/tickets/<id>')
def lookup(id):
    item = g.db.execute("SELECT id AS ticketId,code,eventId,status,checkedIn FROM tickets WHERE id=?",
                        (id,)).fetchone()
    if not item:
        return {'error':'ticket_not_found'},404
    return dict(item) | {'checkedIn':bool(item['checkedIn'])}


app.register_blueprint(partner)
