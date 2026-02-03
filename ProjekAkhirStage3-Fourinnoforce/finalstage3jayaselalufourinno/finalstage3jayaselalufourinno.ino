#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>


const char* ssid = "namawifi"; 
const char* password = "passwordwifi";
const char* mqtt_server = "broker.hivemq.com"; 

const char* topic_suhu   = "proyek_fourinnoforce/dapur/suhu";
const char* topic_lembab = "proyek_fourinnoforce/dapur/kelembapan";
const char* topic_gas    = "proyek_fourinnoforce/dapur/gas";
const char* topic_output = "proyek_fourinnoforce/dapur/output";

#define DHTPIN 4
#define DHTTYPE DHT22
#define PIN_GAS 34
#define PIN_BUZZER 13

WiFiClient espClient;
PubSubClient client(espClient);
DHT dht(DHTPIN, DHTTYPE);


void callback(char* topic, byte* payload, unsigned int length) {
  String pesan = "";
  for (int i = 0; i < length; i++) {
    pesan += (char)payload[i];
  }
  
  Serial.print("Pesan masuk: ");
  Serial.println(pesan);

  
  if (pesan == "BAHAYA") {
    Serial.println(">> SIRENE NYALA! <<");
    digitalWrite(PIN_BUZZER, LOW);  // low = nyala
    
  } else if (pesan == "AMAN") {
    Serial.println(">> Kondisi Aman. <<");
    digitalWrite(PIN_BUZZER, HIGH); // high = mati
  }
}

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Konek ke WiFi: ");
  Serial.println(ssid);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi Terhubung!");
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("Menghubungkan ke MQTT...");
    String clientId = "ESP32-Dapur-" + String(random(0xffff), HEX);
    
    if (client.connect(clientId.c_str())) {
      Serial.println("BERHASIL!");
      client.subscribe(topic_output);
    } else {
      Serial.print("Gagal, rc=");
      Serial.print(client.state());
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  dht.begin();
  
  pinMode(PIN_BUZZER, OUTPUT);
  
  digitalWrite(PIN_BUZZER, HIGH); 
  
  Serial.println("Sedang memanaskan sensor MQ-2...");
  delay(3000); 

  setup_wifi();
  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);
}

void loop() {
  if (!client.connected()) reconnect();
  client.loop(); 


  float t = dht.readTemperature();
  float h = dht.readHumidity();
  int gasRaw = analogRead(PIN_GAS);

 
  if (isnan(t) || isnan(h)) {
    Serial.println("Gagal baca DHT!");
    return;
  }


  char tempStr[8], humStr[8], gasStr[8];
  dtostrf(t, 1, 2, tempStr);
  dtostrf(h, 1, 2, humStr);
  itoa(gasRaw, gasStr, 10);

  //Kirim ke MQTT
  client.publish(topic_suhu, tempStr);
  client.publish(topic_lembab, humStr);
  client.publish(topic_gas, gasStr);

  Serial.print("Suhu: "); 
  Serial.print(tempStr);
  Serial.print(" °C | RH: "); 
  Serial.print(humStr);          
  Serial.print(" % | Gas: "); 
  Serial.println(gasRaw);

  delay(1000);
}