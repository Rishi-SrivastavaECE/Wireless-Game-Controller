#include <WiFi.h>
#include <LittleFS.h>
#include <HTTPSServer.hpp>
#include <SSLCert.hpp>
#include <HTTPRequest.hpp>
#include <HTTPResponse.hpp>
#include "cert.h"
#include "key.h"

using namespace httpsserver;

SSLCert cert(cert_der, cert_der_len, key_der, key_der_len);
HTTPSServer server(&cert);

void handleRoot(HTTPRequest* req, HTTPResponse* res) {
  File f = LittleFS.open("/index.html", "r");
  if (!f) { res->setStatusCode(500); res->println("No page"); return; }
  res->setHeader("Content-Type", "text/html");
  uint8_t buf[512];
  size_t n;
  while ((n = f.read(buf, sizeof(buf))) > 0) res->write(buf, n);
  f.close();
}

struct ControllerState {
  float steering = 0;
  bool accelerate = false, reverse = false, jump = false, boost = false;
  uint32_t lastUpdate = 0;
} ctl;

void handleCommand(HTTPRequest* req, HTTPResponse* res) {
  char body[64];
  size_t n = req->readBytes((byte*)body, sizeof(body) - 1);
  body[n] = 0;

  float s; int a, r, j, b;
  if (sscanf(body, "%f,%d,%d,%d,%d", &s, &a, &r, &j, &b) == 5) {
    ctl.steering   = s;
    ctl.accelerate = a;
    ctl.reverse    = r;
    ctl.jump       = j;
    ctl.boost      = b;
    ctl.lastUpdate = millis();
    res->setHeader("Content-Type", "text/plain");
    res->print("OK");
  } else {
    res->setStatusCode(400);
    res->print("Bad");
  }
}

void handleState(HTTPRequest* req, HTTPResponse* res) {
  char out[64];
  snprintf(out, sizeof(out), "%.1f,%d,%d,%d,%d,%lu",
           ctl.steering, ctl.accelerate, ctl.reverse, ctl.jump, ctl.boost,
           (unsigned long)(millis() - ctl.lastUpdate));
  res->setHeader("Content-Type", "text/plain");
  res->setHeader("Cache-Control", "no-store");
  res->print(out);
}
const char* ssid = "SiliconPen_Controller";
const char* password = "12345678";

bool initialiseFilesystem() {
  if (!LittleFS.begin(true)) {      // true = format if mount fails
    Serial.println("LittleFS mount failed");
    return false;
  }
  if (!LittleFS.exists("/index.html")) {
    Serial.println("index.html missing: run Upload Filesystem Image");
    return false;
  }
  return true;
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("\n=== HTTPS BUILD ===");

  Serial.println("1. filesystem...");
  if (!initialiseFilesystem()) {
    Serial.println("FILESYSTEM FAILED, halting");
    while (true) delay(1000);
  }
  Serial.println("2. filesystem OK");

  WiFi.mode(WIFI_AP);
  WiFi.softAP(ssid, password);
  WiFi.setSleep(false);
  Serial.print("3. AP up: ");
  Serial.println(WiFi.softAPIP());

  server.registerNode(new ResourceNode("/", "GET", &handleRoot));
  server.registerNode(new ResourceNode("/command", "POST", &handleCommand));
  server.registerNode(new ResourceNode("/state", "GET", &handleState));
  Serial.println("4. nodes registered");

  server.start();
  Serial.println("5. server.start() returned");
  Serial.print("Running: ");
  Serial.println(server.isRunning() ? "yes" : "no");
}

void loop() {
  server.loop();

  if (millis() - ctl.lastUpdate > 500) {      // failsafe first, so the output reflects it
    ctl.accelerate = ctl.reverse = ctl.jump = ctl.boost = false;
    ctl.steering = 0;
  }

  static uint32_t lastTx = 0;
  if (millis() - lastTx >= 20) {              // 50 lines per second
    lastTx = millis();
    Serial.printf("S,%.1f,%d,%d,%d,%d\n",
                  ctl.steering, ctl.accelerate, ctl.reverse, ctl.jump, ctl.boost);
  }
}