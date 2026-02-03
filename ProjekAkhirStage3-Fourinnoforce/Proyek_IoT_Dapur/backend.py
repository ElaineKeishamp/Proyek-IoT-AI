import joblib
import pandas as pd
import paho.mqtt.client as mqtt
import csv
import os
import time
from datetime import datetime


MQTT_BROKER = "broker.hivemq.com"
TOPIC_SUHU = "proyek_fourinnoforce/dapur/suhu"
TOPIC_LEMBAB = "proyek_fourinnoforce/dapur/kelembapan"
TOPIC_GAS = "proyek_fourinnoforce/dapur/gas"
TOPIC_OUTPUT = "proyek_fourinnoforce/dapur/output"


FILE_MODEL = "model_terbaru.pkl"       
FILE_CSV = "log_data_iot.csv"          

# models
try:
    model = joblib.load(FILE_MODEL)
    print(f"✅ Otak AI '{FILE_MODEL}' berhasil dimuat!")
except:
    print(f"⚠️ ERROR: File '{FILE_MODEL}' tidak ditemukan di folder ini!")
    print("   Cek apakah kamu sudah merename file .pkl nya?")
    model = None

# csv
if not os.path.exists(FILE_CSV):
    with open(FILE_CSV, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'temperature', 'humidity', 'gas_level', 'status_ai'])

def simpan_log(ts, t, h, g, status):
    try:
        with open(FILE_CSV, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([ts, t, h, g, status])
    except: pass

# mqtt
current_data = {"suhu": None, "lembab": None, "gas": None}

def on_connect(client, userdata, flags, rc):
    print("Terhubung ke Server MQTT! Menunggu data alat...")
    client.subscribe([(TOPIC_SUHU, 0), (TOPIC_LEMBAB, 0), (TOPIC_GAS, 0)])

def on_message(client, userdata, msg):
    global current_data
    try:
        val = float(msg.payload.decode())
        if msg.topic == TOPIC_SUHU: current_data["suhu"] = val
        elif msg.topic == TOPIC_LEMBAB: current_data["lembab"] = val
        elif msg.topic == TOPIC_GAS: current_data["gas"] = int(val)

        # kelengkapan data
        if None not in current_data.values():
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            t, h, g = current_data["suhu"], current_data["lembab"], current_data["gas"]
            
            # --- AI PREDIKSI ---
            status = "AMAN"
            if model:
                pred = model.predict(pd.DataFrame([[t, h, g]], columns=['temperature', 'humidity', 'gas_level']))[0]
                status = pred
            
            # Safety Net (Jaga-jaga kalau AI error tapi gas tinggi)
            if g > 2000: status = "BAHAYA"

            # Tampilkan di Terminal VS Code
            print(f"[{ts}] Suhu: {t} | Kelembapan: {h} | Gas: {g} | Status: {status}")

            # Kirim Perintah ke Alat (Buzzer)
            cmd = "BAHAYA" if status == "BAHAYA" else "AMAN"
            client.publish(TOPIC_OUTPUT, cmd)

            # Simpan ke CSV
            simpan_log(ts, t, h, g, status)

            # Reset gas
            current_data["gas"] = None

    except Exception as e:
        print(f"Error: {e}")



client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
print("🔄 Menghubungkan ke Broker...")
client.connect(MQTT_BROKER, 1883, 60)
client.loop_forever()