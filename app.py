# -*- coding: utf-8 -*-
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import sqlite3, os, json
from datetime import datetime

app = Flask(__name__)
CORS(app)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['TEMPLATES_AUTO_RELOAD'] = True

@app.after_request
def no_cache(r):
    r.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    r.headers['Pragma'] = 'no-cache'
    r.headers['Expires'] = '0'
    return r

DB = os.path.join(os.path.dirname(__file__), 'database.db')
INITIAL_ITEMS = [
    (1,'Air Kelapa','ltr','LM','',0,5),(2,'Asam Jawa','kg','LM','',0,1),
    (3,'Ayam Fillet','kg','BB','',0,5),(4,'Ayam Potong','kg','BB','',0,5),
    (5,'Bawang Bombay','kg','LM','',0,3),(6,'Bawang Goreng','kg','LM','',0,2),
    (7,'Bawang Merah','kg','LM','',0,5),(8,'Bawang Putih','kg','LM','',0,5),
    (9,'Bawang Putih Desaku','lsn','SJ','',0,3),(10,'Beras','kg','LM','',0,20),
    (11,'Beras Topi Koki','kg','LM','',0,10),(12,'Bihun, Rose Brand','bks','SJ','',0,5),
    (13,'Boneless Chicken Breast (Dada)','kg','BB','',0,5),(14,'Buah Anggur Merah','kg','LM','',0,2),
    (15,"Buah Apel Fuji @ 100'S",'kg','LM','',0,3),(16,'Buah Jeruk Brastagi C','kg','LM','',0,3),
    (17,'Buah Jeruk Brastagi D Top','kg','LM','',0,3),(18,'Buah Jeruk Wogan XL','kg','LM','',0,3),
    (19,'Buah Kelengkeng','kg','LM','',0,2),(20,'Buah Kurma','dus','LM','',0,1),
    (21,'Buah Melon','kg','LM','',0,3),(22,'Buah Naga','kg','LM','',0,3),
    (23,'Buah Naga Gread A','kg','','',0,2),(24,'Buah Nanas','kg','','',0,3),
    (25,'Buah Pir','kg','LM','',0,2),(26,'Buah Pisang Ambon','kg','LM','',0,3),
    (27,'Buah Pisang Putri','kg','LM','',0,3),(28,'Buah Salak','kg','LM','',0,2),
    (29,'Buah Semangka','kg','LM','',0,3),(30,'Buah Strawberry','kg','LM','',0,2),
    (31,'Bumbu Balado @200grm','bks','SJ','',0,5),(32,'Bumbu Gulai Desaku 12,5grm','pcs','SJ','',0,10),
    (33,'Bumbu Gulai Desaku 15grm','pcs','SJ','',0,10),(34,'Bumbu Malbi, Basah','kg','LM','',0,1),
    (35,'Bumbu Malbi, Kering Premium','kg','LM','',0,1),(36,'Bumbu Marinasi (Basah)','kg','LM','',0,1),
    (37,'Bumbu Marinasi Bubuk','kg','LM','',0,1),(38,'Bumbu Marinasi Desaku','lsn','SJ','',0,3),
    (39,'Bumbu Nasi Kuning Kering','bks','SJ','',0,5),(40,'Bumbu Rendang, Indofood','lsn','SJ','',0,5),
    (41,'Bumbu Semur','kg','LM','',0,1),(42,'Buncis','kg','LM','',0,5),
    (43,'Bunga Lawang','kg','LM','',0,1),(44,'Burger','pcs','SA','',0,20),
    (45,'Cabe Burung','kg','LM','',0,2),(46,'Cabe Hijau','kg','LM','',0,3),
    (47,'Cabe Kering','kg','LM','',0,1),(48,'Cabe Merah','kg','LM','',0,5),
    (49,'Cabe Rawit','kg','','',0,3),(50,'Chicken Drumpstic','kg','BB','',0,5),
    (51,'Chicken Frozen Bone','kg','BB','',0,5),(52,'Chicken Wings','kg','BB','',0,5),
    (53,'Cuka Dixi @ 650 ml','btl','LM','',0,3),(54,'Daging Sapi','kg','BB','',0,5),
    (55,'Daun Bawang','kg','LM','',0,3),(56,'Daun Curry','kg','LM','',0,1),
    (57,'Daun Jeruk','kg','LM','',0,1),(58,'Daun Kemangi','kg','','',0,2),
    (59,'Daun Kunyit','kg','LM','',0,1),(60,'Daun Pandan','kg','LM','',0,2),
    (61,'Daun Salam','kg','LM','',0,1),(62,'Daun SOP','kg','LM','',0,2),
    (63,'Demi Glace, Knor','ktk','SJ','',0,2),(64,'Fillet Chicken Breast (Dada)','kg','BB','',0,5),
    (65,'Fillet Chicken Leg (Fillet Paha)','kg','BB','',0,5),(66,'Frisian Flag @ 540 grm','klg','SJ','',0,5),
    (67,'Garam','kg','LM','',0,3),(68,'Gula Merah','kg','LM','',0,3),
    (69,'Gula Pasir, Gulaku','kg','LM','',0,5),(70,'Ikan Dori Fillet','kg','BB','',0,3),
    (71,'Ikan Fillet (Fillet Dori Premium)','kg','BB','',0,3),(72,'Ikan Gabus Giling','kg','BB','',0,3),
    (73,'Ikan Kakap Giling','kg','BB','',0,3),(74,'Ikan Tenggiri Giling','kg','BB','',0,3),
    (75,'Jagung Pipil','kg','LM','',0,5),(76,'Jagung Putren','kg','LM','',0,3),
    (77,'Jahe','kg','LM','',0,2),(78,'Jahe Bubuk','kg','LM','',0,1),
    (79,'Jamur Kancing, Mamata','klg','SJ','',0,5),(80,'Jamur Kuping','kg','LM','',0,2),
    (81,'Jeruk Kunci','kg','LM','',0,2),(82,'Jinten','kg','LM','',0,1),
    (83,'Kacang Hijau','kg','SJ','',0,3),(84,'Kacang Panjang','kg','LM','',0,3),
    (85,'Kacang Polong','kg','LM','',0,3),(86,'Kacang Tanah','kg','LM','',0,3),
    (87,'Kapulaga','kg','','',0,1),(88,'Kayu Manis','kg','LM','',0,1),
    (89,'Kecap Asin','kg','LM','',0,2),(90,'Kecap Manis ABC','kg','LM','',0,3),
    (91,'Kecap Manis, Cap Bango','kg','SJ','',0,3),(92,'Keju Kraft Chedar 170 grm','pcs','','',0,3),
    (93,'Keju Slice (Prochiz Gold)','pcs','LM','',0,5),(94,'Keju Slice, Emina','pcs','SJ','',0,5),
    (95,'Kemiri','kg','LM','',0,2),(96,'Kentang','kg','LM','',0,5),
    (97,'Ketumbar','kg','LM','',0,1),(98,'Ketumbar Bubuk','kg','LM','',0,1),
    (99,'Ketumbar Bubuk Desaku','lsn','SJ','',0,2),(100,'Ketumbar Bubuk, Premium','kg','LM','',0,1),
    (101,'Kol','kg','LM','',0,5),(102,'Kunyit','kg','LM','',0,2),
    (103,'Kunyit Bubuk','kg','LM','',0,1),(104,'Labu Siam','kg','LM','',0,5),
    (105,'Lada Bubuk','kg','LM','',0,1),(106,'Laos / Lengkuas','kg','LM','',0,2),
    (107,'Lea & Perrins','btl','SJ','',0,2),(108,'Lengkuas','kg','LM','',0,2),
    (109,'Masako Ayam','kg','LM','',0,2),(110,'Masako Besar','kg','LM','',0,2),
    (111,'Mentega Blue Band 1 kg','kg','SJ','',0,3),(112,'Mentega Filma @ 200 grm','kg','LM','',0,5),
    (113,'Mie Kuning, Doroku','bks','SJ','',0,10),(114,'Minyak Goreng, Fortune','kg','LM','',0,10),
    (115,'Pala','kg','SJ','',0,1),(116,'Paprika Bubuk','kg','SJ','',0,1),
    (117,'Parsley','pac','SJ','',0,2),(118,'Roti Bundar','bh','SA','',0,20),
    (119,'Roti Rasa','bh','SA','',0,20),(120,'Roti Tawar','pcs','','',0,10),
    (121,'Santan','kg','LM','',0,3),(122,'Santan Kara, @ 1 ltr','ltr','SJ','',0,3),
    (123,'Saus Balado @200grm','bks','SJ','',0,5),(124,'Saus Balado Belibis @ 600 grm','pcs','SJ','',0,3),
    (125,'Saus Cabe Sachet','bh','LM','',0,20),(126,'Saus Lada Hitam','kg','LM','',0,2),
    (127,'Saus Mayonaise Premium','kg','LM','',0,2),(128,'Saus Sambal ABC','kg','LM','',0,3),
    (129,'Saus Sambal Belibis Premium','pcs','SJ','',0,3),(130,'Saus Sambal Sasa','kg','LM','',0,3),
    (131,'Saus Teriyaki','btl','SJ','',0,2),(132,'Saus Tiram','kg','LM','',0,2),
    (133,'Saus Tomat Sasa','kg','LM','',0,3),(134,'Saus Tomat, Del Monte','kg','SJ','',0,3),
    (135,'Sawi Caisim (Sawi Hijau)','kg','LM','',0,5),(136,'Sawi Putih','kg','LM','',0,5),
    (137,'Selada','kg','LM','',0,3),(138,'Sereh','kg','LM','',0,2),
    (139,'Smoke Beef','kg','BB','',0,2),(140,'Susu Dancow 36 S','kg','SJ','',0,2),
    (141,'Susu Fraser & Neave','klg','SJ','',0,5),(142,"Susu Frisian Flag 36'S",'kg','SJ','',0,2),
    (143,'Susu Frisian Flag Jumbo','kg','SJ','',0,2),(144,'Susu Kental Manis, Indomilk','klg','SJ','',0,5),
    (145,'Susu UHT Ultra','kg','SJ','',0,5),(146,'Susu UHT, Frisian Flag','kg','SJ','',0,5),
    (147,"Susu Ultra Milk 40'S",'kg','SJ','',0,2),(148,'Susu, 40 pcs @ Rp. 2.900','dus','SA','',0,2),
    (149,'Tahu Goreng','kg','SA','',0,5),(150,'Tahu Putih','bh','SA','',0,10),
    (151,'Telur Ayam','kg','BB','',0,5),(152,'Telur Puyuh','kg','BB','',0,3),
    (153,'Tempe Besar','pcs','SA','',0,10),(154,'Tempe Sedang','pcs','SA','',0,10),
    (155,'Tepung Beras Rose Brand','kg','SJ','',0,3),(156,'Tepung Gandum','kg','SJ','',0,3),
    (157,'Tepung Kentucky','kg','SJ','',0,3),(158,'Tepung Maizena (Maizenaku)','kg','SJ','',0,2),
    (159,'Tepung Panir @10kg','zak','SJ','',0,1),(160,'Tepung Sagu Cap Tani @500grm','kg','SJ','',0,3),
    (161,'Tepung Sajiku','kg','SJ','',0,3),(162,'Tepung Serbaguna','kg','SJ','',0,3),
    (163,'Tepung Tapioka','kg','','',0,3),(164,'Tepung Terigu','kg','SJ','',0,5),
    (165,'Terasi','kg','','',0,1),(166,'Timun','kg','LM','',0,5),
    (167,'Toge','kg','LM','',0,3),(168,'Tomat','kg','LM','',0,5),
    (169,'Tongcai','kg','','',0,1),(170,'Ubi Ungu','kg','LM','',0,3),
    (171,'Udang Kering / Ebi','kg','LM','',0,1),(172,'Wortel','kg','LM','',0,5),
    (173,'Wijen Putih','kg','SJ','',0,1),
]

# -- Init DB --
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS items (
        id      INTEGER PRIMARY KEY,
        no      INTEGER,
        nama    TEXT NOT NULL,
        sat     TEXT,
        sup     TEXT,
        exp     TEXT DEFAULT '',
        stok    REAL DEFAULT 0,
        min_stok REAL DEFAULT 0,
        is_new  INTEGER DEFAULT 0
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS transaksi (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        waktu   TEXT,
        nama    TEXT,
        tipe    TEXT,
        qty     REAL,
        sat     TEXT,
        exp     TEXT DEFAULT '',
        ket     TEXT DEFAULT ''
    )''')
    # Seed data jika kosong
    c.execute('SELECT COUNT(*) FROM items')
    if c.fetchone()[0] == 0:
        c.executemany(
            'INSERT INTO items (no,nama,sat,sup,exp,stok,min_stok) VALUES (?,?,?,?,?,?,?)',
            INITIAL_ITEMS
        )
    conn.commit()
    conn.close()

# -- API: Items --
@app.route('/api/items', methods=['GET'])
def get_items():
    conn = get_db()
    rows = conn.execute('SELECT * FROM items ORDER BY no').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/items', methods=['POST'])
def add_item():
    d = request.json
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT MAX(no) FROM items')
    max_no = c.fetchone()[0] or 173
    c.execute(
        'INSERT INTO items (no,nama,sat,sup,exp,stok,min_stok,is_new) VALUES (?,?,?,?,?,?,?,1)',
        (max_no+1, d['nama'], d.get('sat','kg'), d.get('sup',''), d.get('exp',''), d.get('stok',0), d.get('min',0))
    )
    new_id = c.lastrowid
    conn.commit()
    row = conn.execute('SELECT * FROM items WHERE id=?', (new_id,)).fetchone()
    conn.close()
    return jsonify(dict(row)), 201

@app.route('/api/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    d = request.json
    conn = get_db()
    conn.execute(
        'UPDATE items SET nama=?,sat=?,sup=?,exp=?,stok=?,min_stok=? WHERE id=?',
        (d['nama'], d['sat'], d.get('sup',''), d.get('exp',''), d['stok'], d['min'], item_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'ok': True})

@app.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    conn = get_db()
    conn.execute('DELETE FROM items WHERE id=?', (item_id,))
    conn.commit()
    conn.close()
    return jsonify({'ok': True})

# -- API: Transaksi --
@app.route('/api/transaksi', methods=['GET'])
def get_transaksi():
    conn = get_db()
    rows = conn.execute('SELECT * FROM transaksi ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/transaksi', methods=['POST'])
def add_transaksi():
    d = request.json
    item_id = d.get('item_id')
    tipe = d.get('tipe')
    qty = float(d.get('qty', 0))
    exp = d.get('exp', '')
    ket = d.get('ket', '')

    conn = get_db()
    item = conn.execute('SELECT * FROM items WHERE id=?', (item_id,)).fetchone()
    if not item:
        conn.close()
        return jsonify({'error': 'Item tidak ditemukan'}), 404

    stok = item['stok']
    if tipe == 'keluar' and qty > stok:
        conn.close()
        return jsonify({'error': f'Stok tidak mencukupi. Stok saat ini: {stok} {item["sat"]}'}), 400

    new_stok = round(stok + qty if tipe == 'masuk' else stok - qty, 2)
    new_exp = exp if (tipe == 'masuk' and exp) else item['exp']

    conn.execute('UPDATE items SET stok=?, exp=? WHERE id=?', (new_stok, new_exp, item_id))
    waktu = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn.execute(
        'INSERT INTO transaksi (waktu,nama,tipe,qty,sat,exp,ket) VALUES (?,?,?,?,?,?,?)',
        (waktu, item['nama'], tipe, qty, item['sat'], exp, ket)
    )
    conn.commit()
    conn.close()
    return jsonify({'ok': True, 'new_stok': new_stok}), 201

@app.route('/api/transaksi', methods=['DELETE'])
def clear_transaksi():
    conn = get_db()
    conn.execute('DELETE FROM transaksi')
    conn.commit()
    conn.close()
    return jsonify({'ok': True})

# -- Frontend --
@app.route('/')
def index():
    return render_template('index.html')

# Inisialisasi DB saat module diload (termasuk oleh gunicorn)
init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
