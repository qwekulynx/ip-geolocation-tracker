import os
import geoip2.database
from flask import Flask, request
import psycopg2
from datetime import datetime

app = Flask(__name__)

DB_HOST = os.environ['DB_HOST']
DB_NAME = os.environ['DB_NAME']
DB_USER = os.environ['DB_USER']
DB_PASSWORD = os.environ['DB_PASSWORD']
GEOIP_DB = "GeoLite2-City.mmdb"

def save_to_db(ip, city, country, timestamp):
    conn = psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO logins (ip, city, country, timestamp) VALUES (%s, %s, %s, %s)",
        (ip, city, country, timestamp)
    )
    conn.commit()
    cur.close()
    conn.close()

@app.route('/login', methods=['GET'])
def login():
    ip = request.remote_addr
    timestamp = datetime.utcnow().isoformat()
    city = country = None

    try:
        with geoip2.database.Reader(GEOIP_DB) as reader:
            response = reader.city(ip)
            city = response.city.name
            country = response.country.name
    except Exception as e:
        print(f"[GeoIP Error] {e}")

    save_to_db(ip, city, country, timestamp)

    return {
        "ip": ip,
        "city": city,
        "country": country,
        "timestamp": timestamp
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

