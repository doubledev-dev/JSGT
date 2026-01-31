#include <ESP32Servo.h>

static const int drvPin = 25;
static const int strPin = 26;
Servo drv;
Servo str;

void setup()
{
    Serial.begin(115200);

    drv.attach(drvPin, 1000, 2000); // บอกช่วงชัดเจน
    drv.writeMicroseconds(1500);    // neutral

    str.attach(strPin);
    delay(3000);   // arm ESC
    str.write(75); // RIGHT - 125 | LEFT - 75
}

void loop()
{

    // ===== เดินหน้า =====
    Serial.println("Forward");
    drv.writeMicroseconds(1700);
    delay(3000);

    str.write(75);

    // ===== หยุด =====
    drv.writeMicroseconds(1500);
    delay(1000);

    // ===== เบรก =====
    Serial.println("Brake");
    drv.writeMicroseconds(1300);
    delay(1500);

    str.write(100);

    // ===== กลับ neutral =====
    drv.writeMicroseconds(1500);
    delay(1000);

    // ===== ถอย =====
    Serial.println("Reverse");
    drv.writeMicroseconds(1300);
    delay(3000);

    str.write(125);

    // ===== หยุด =====
    drv.writeMicroseconds(1500);
    delay(3000);

    // for(int spd = 1500; spd <= 1700; spd++){
    //   drv.writeMicroseconds(spd);
    //   Serial.println(spd);
    //   delay(20);
    // }

    // for(int posDegrees = 75; posDegrees <= 125; posDegrees++) {
    //   str.write(posDegrees);
    //   Serial.println(posDegrees);
    //   delay(20);
    // }

    // for(int spd = 1700; spd >= 1500; spd--){
    //   drv.writeMicroseconds(spd);
    //   Serial.println(spd);
    //   delay(20);
    // }

    // delay(500);

    // for(int spd = 1500; spd >= 1000; spd--){
    //   drv.writeMicroseconds(spd);
    //   Serial.println(spd);
    //   delay(20);
    // }

    // for(int posDegrees = 125; posDegrees >= 75; posDegrees--) {
    //   str.write(posDegrees);
    //   Serial.println(posDegrees);
    //   delay(20);
    // }

    // for(int spd = 1200; spd <= 1500; spd++){
    //   drv.writeMicroseconds(spd);
    //   Serial.println(spd);
    //   delay(20);
    // }
}
