
import network
import time
import machine
from umqtt.robust import MQTTClient

# --- !!! MODIFY WIFI CREDENTIALS HERE !!! ---
ssid = "cave of the elder"
password = "seraphim"
# --- !!! END WIFI MODIFICATION !!! ---

# --- MQTT Configuration ---
# Using a public broker for this lab
mqtt_broker = "broker.hivemq.com"
# A unique ID for your device. machine.unique_id() makes it unique.
client_id = "esp32_pattar314" 
# The topic we will publish to AND subscribe from
control_topic = "wyohack/pat/led/command"
status_topic = "wyohack/pat/led/status"
print(f"Device Client ID: {client_id}")
print(f"Control Topic: {control_topic}")
print(f"Status Topic: {status_topic}")
# ---------------------------

# --- Hardware Setup ---

# Output: chosen output pin is 32
led_pin_num = 14
led = machine.Pin(led_pin_num, machine.Pin.OUT)
led.off() # Start with the LED off
print(f"LED configured on Pin {led_pin_num}")
# --------------------
#
# --- MQTT Callback Function ---
# This function is called whenever a message arrives on a subscribed topic.
def handle_incoming_message(topic, msg):
    print(f"Received - Topic: '{topic.decode()}', Message: '{msg.decode()}'")
    command = msg.decode().upper() # Convert to uppercase for case-insensitivity
    
    if command == "ON":
        led.on()  # Turn the physical LED ON
        mqtt_client.publish(status_topic, "on".encode())
        print("Action: LED Turned ON")
    elif command == "OFF":
        led.off() # Turn the physical LED OFF
        mqtt_client.publish(status_topic, "off".encode())
        print("Action: LED Turned OFF")
    else:
        print(f"Action: Unknown command '{command}' ignored.")
# ---------------------------

# --- Wi-Fi Connection Function ---
def connect_wifi(sta_if, ssid, password):
    print(f"Connecting to WiFi network: {ssid}...")
    if not sta_if.isconnected():
        sta_if.active(True)
        sta_if.connect(ssid, password)
        max_wait = 15
        while not sta_if.isconnected() and max_wait > 0:
            print(".", end="")
            time.sleep(1)
            max_wait -= 1
        print()
    if sta_if.isconnected():
        print("WiFi Connection Successful!")
        print("Network Config:", sta_if.ifconfig())
        return True
    else:
        print("!!! WiFi Connection Failed !!!")
        return False
# ---------------------------

# --- Main Execution ---
print("--- Starting ESP32 MQTT Loopback Demo ---")
wlan = network.WLAN(network.STA_IF)

if connect_wifi(wlan, ssid, password):
    mqtt_client = None # Initialize variable
    try:
        # Instantiate and Connect MQTT Client
        mqtt_client = MQTTClient(client_id, mqtt_broker, keepalive=60)
        mqtt_client.set_callback(handle_incoming_message) # IMPORTANT: Set callback first
        
        print(f"Connecting to MQTT broker: {mqtt_broker}...")
        mqtt_client.connect()
        print("MQTT Connected!")

        # Subscribe to the control topic to receive our own messages
        mqtt_client.subscribe(control_topic)
        print(f"Subscribed to '{control_topic}'. Waiting for messages...")

        # --- Main Loop ---
        # In this
        while True:
            # 1. Check for incoming messages (non-blocking)
            mqtt_client.check_msg()
            time.sleep(0.5)


        # --- End Main Loop ---

    except OSError as e:
        print(f"MQTT/Network Error: {e}")
        print("Resetting device in 5 seconds...")
        time.sleep(5)
        machine.reset()
    finally:
        if mqtt_client:
            mqtt_client.disconnect()
        print("MQTT Disconnected. Script finished.")
else:
    print("Cannot start MQTT loop without WiFi.")