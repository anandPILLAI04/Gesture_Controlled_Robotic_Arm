#include <ACB_ARM.h>
ACB_ARM ARM;

void setup() {
  ARM.ARM_init(5,16,17,18); // The parameters are four Servo pins
  Serial.begin(115200);  // set the baud rate to 115200
}


void loop() {
  
}
