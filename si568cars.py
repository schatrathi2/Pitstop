import json
import time
import paho.mqtt.client as mqtt

class CarController:
    def __init__(self, carname):
        self.carname = carname
        self.MQTT_BROKER = "10.236.152.163"
        self.MQTT_PORT = 1883
        self.MQTT_CLIENT_ID = "picarx_controller"
        self.MQTT_TOPIC_COMMANDS = f"{self.carname}/control"
        self.MQTT_TOPIC_CAMERA_REQUEST = f"{self.carname}/camera/request"
        self.MQTT_TOPIC_CAMERA_RESPONSE = f"{self.carname}/camera"
        self.photo_data = None
        self.client = None
        self.init_mqtt()

    def init_mqtt(self):
        # Create the MQTT client and set up the callback function
        self.client = mqtt.Client(client_id=self.MQTT_CLIENT_ID)
        self.client.username_pw_set('car', 'si568toss')

        def on_message(client, userdata, msg):
            if msg.topic == self.MQTT_TOPIC_CAMERA_RESPONSE:
                print("📥 Photo data received.")
                self.photo_data = msg.payload

        # Setup MQTT
        self.client.on_message = on_message
        self.client.connect(self.MQTT_BROKER, self.MQTT_PORT, 60)
        self.client.subscribe(self.MQTT_TOPIC_CAMERA_RESPONSE)
        self.client.loop_start()

    def send_command(self, action, duration, speed=30, angle=0):
        message = json.dumps({
            "action": action,
            "duration": duration,
            "speed": speed,
            "angle": angle,
        })
        print(f"Sending: {message}")
        self.client.publish(self.MQTT_TOPIC_COMMANDS, message)
        time.sleep(duration + 1)

    def request_photo(self, timeout=5):
        self.photo_data = None
        self.client.publish(self.MQTT_TOPIC_CAMERA_REQUEST, "")
        print("📸 Photo request sent...")

        start_time = time.time()
        while self.photo_data is None and time.time() - start_time < 5:
            time.sleep(0.1)

        if self.photo_data is None:
            raise TimeoutError("Photo request timed out.")

        print("✅ Photo received successfully!")
        return self.photo_data

# Example usage
if __name__ == "__main__":
    carname = "honk"
    controller = CarController(carname)
    controller.init_mqtt()

    # Sending a command
    controller.send_command("move", 10, speed=50, angle=10)

    # Requesting a photo
    try:
        photo = controller.request_photo(timeout=5)
        print(f"Received photo: {photo}")
    except TimeoutError:
        print("Failed to receive photo.")