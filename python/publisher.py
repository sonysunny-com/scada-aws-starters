
# Minimal MQTT publisher to AWS IoT Core using X.509 certs.
# Fill in ENDPOINT, and point to your certs/keys.

import json
import time
import argparse
from awscrt import io, mqtt
from awsiot import mqtt_connection_builder

ENDPOINT = "YOUR_IOT_ENDPOINT_HERE"  # e.g., a1b2c3d4e5f6-ats.iot.us-west-2.amazonaws.com
CLIENT_ID = "plc-01"
TOPIC = "plant/lineA/station1/telemetry"
ROOT_CA_PATH = "../certs/AmazonRootCA1.pem"
CERT_PATH = "../certs/certificate.pem.crt"
KEY_PATH = "../certs/private.pem.key"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10, help="Messages to publish")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between messages")
    args = parser.parse_args()

    event_loop_group = io.EventLoopGroup(1)
    host_resolver = io.DefaultHostResolver(event_loop_group)
    client_bootstrap = io.ClientBootstrap(event_loop_group, host_resolver)

    mqtt_connection = mqtt_connection_builder.mtls_from_path(
        endpoint=ENDPOINT,
        cert_filepath=CERT_PATH,
        pri_key_filepath=KEY_PATH,
        client_bootstrap=client_bootstrap,
        ca_filepath=ROOT_CA_PATH,
        client_id=CLIENT_ID,
        clean_session=True,
        keep_alive_secs=30,
    )

    print(f"Connecting to {ENDPOINT} with client ID '{CLIENT_ID}'...")
    connect_future = mqtt_connection.connect()
    connect_future.result()
    print("Connected.")

    try:
        for i in range(args.count):
            payload = {
                "deviceId": CLIENT_ID,
                "ts": int(time.time() * 1000),
                "sensors": {
                    "temp_c": round(65 + i * 0.5, 2),
                    "pressure_kpa": round(200 + i * 1.1, 2)
                }
            }
            mqtt_connection.publish(
                topic=TOPIC,
                payload=json.dumps(payload),
                qos=mqtt.QoS.AT_LEAST_ONCE
            )
            print(f"Published #{i+1}: {payload}")
            time.sleep(args.interval)
    finally:
        print("Disconnecting...")
        mqtt_connection.disconnect().result()
        print("Disconnected.")

if __name__ == "__main__":
    main()
