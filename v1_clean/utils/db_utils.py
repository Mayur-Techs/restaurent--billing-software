import sqlite3
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def connect():
conn = sqlite3.connect(DB_PATH)
conn.execute('PRAGMA foreign_keys = ON;')
return conn


def init_db():
with connect() as conn:
conn.executescript('''
CREATE TABLE IF NOT EXISTS menu (
id INTEGER PRIMARY KEY AUTOINCREMENT,
item TEXT NOT NULL,
category TEXT,
price REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
id INTEGER PRIMARY KEY AUTOINCREMENT,
mode TEXT NOT NULL, -- Dine-In/Takeaway
payment TEXT NOT NULL, -- Cash/Card/UPI
subtotal REAL NOT NULL,
discount REAL NOT NULL,
gst REAL NOT NULL,
total REAL NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS order_items (
id INTEGER PRIMARY KEY AUTOINCREMENT,
order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
item TEXT NOT NULL,
qty INTEGER NOT NULL,
price REAL NOT NULL
);
''')




def insert_menu_from_csv(csv_path):
import pandas as pd
df = pd.read_csv(csv_path)
with connect() as conn:
conn.execute('DELETE FROM menu;')
conn.executemany(
'INSERT INTO menu(item, category, price) VALUES(?,?,?)',
df[['item','category','price']].itertuples(index=False, name=None)
)




def get_menu() -> List[Tuple]:
with connect() as conn:
cur = conn.execute('SELECT item, category, price FROM menu ORDER BY category, item;')
return cur.fetchall()




def save_order(mode: str, payment: str, summary: Dict, cart: List[Dict]):
with connect() as conn:
cur = conn.execute(
'INSERT INTO orders(mode, payment, subtotal, discount, gst, total) VALUES (?,?,?,?,?,?)',
(mode, payment, summary['subtotal'], summary['discount'], summary['gst'], summary['total'])
)
order_id = cur.lastrowid
conn.executemany(
'INSERT INTO order_items(order_id, item, qty, price) VALUES (?,?,?,?)',
[(order_id, c['item'], c['qty'], c['price']) for c in cart]
)
return order_id




def sales_between(start_date: str, end_date: str):
with connect() as conn:
cur = conn.execute('''
SELECT date(created_at) d, COUNT(*), SUM(total)
FROM orders
WHERE date(created_at) BETWEEN date(?) AND date(?)
GROUP BY date(created_at)
ORDER BY d;
''', (start_date, end_date))
return cur.fetchall()