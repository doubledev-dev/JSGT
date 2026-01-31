#include <WiFi.h>
#include <esp_now.h>
#include <ESP32Servo.h>

static const int drvPin = 25;
static const int strPin = 26;

Servo drv;
Servo str;

typedef struct
{
    int16_t throttle; // -1000 .. +1000
    int16_t steering; // -1000 .. +1000
} ControlPacket;

ControlPacket rx;

// int mapThrottle(int t) {
//   // dead zone
//   if (abs(t) < 50) return 1500;

//   return map(t, -1000, 1000, 1000, 2000);
// }

// int mapSteering(int s) {
//   return map(s, -1000, 1000, 75, 125);
// }

// void onReceive(const uint8_t * mac, const uint8_t *data, int len) {
//   memcpy(&rx, data, sizeof(rx));

//   int escUs = mapThrottle(rx.throttle);
//   int strDeg = mapSteering(rx.steering);

//   drv.writeMicroseconds(escUs);
//   str.write(strDeg);

//   Serial.printf("RX T:%d S:%d → ESC:%d STR:%d\n",
//                 rx.throttle, rx.steering, escUs, strDeg);
// }

void onReceive(const esp_now_recv_info_t *info,
               const uint8_t *data,
               int len)
{

    memcpy(&rx, data, sizeof(rx));

    // int escUs  = mapThrottle(rx.throttle);
    // int strDeg = mapSteering(rx.steering);

    int escUs = rx.throttle;
    int strDeg = rx.steering;

    Serial.printf("%d", escUs);
    Serial.printf(" ");
    Serial.printf("%d\n", strDeg);

    drv.writeMicroseconds(escUs);
    str.write(strDeg);

    Serial.printf(
        "RX from %02X:%02X:%02X:%02X:%02X:%02X | T:%d S:%d\n",
        info->src_addr[0], info->src_addr[1], info->src_addr[2],
        info->src_addr[3], info->src_addr[4], info->src_addr[5],
        rx.throttle, rx.steering);
}

void setup()
{
    Serial.begin(115200);

    drv.attach(drvPin, 1000, 2000);
    str.attach(strPin);

    drv.writeMicroseconds(1500);
    str.write(100);

    delay(3000); // arm ESC

    WiFi.mode(WIFI_STA);
    esp_now_init();
    esp_now_register_recv_cb(onReceive);
}

void loop()
{
    // ว่าง — คุมทั้งหมดจาก packet
}
