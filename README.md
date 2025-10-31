
# scada-aws-starters

A minimal, batteries-included starter kit to get **one SCADA/PLC data stream** flowing into **AWS IoT Core** and landing in **Amazon S3** via **IoT Rules + Kinesis Data Firehose**. It also includes a **Node‑RED flow** for local visualization and a **Python publisher** to simulate a field device.

> You don't need to know AWS deeply to follow this — start with the Python simulator and Node‑RED, then deploy the CloudFormation template when ready.

## What’s inside

- `policy/aws_iot_policy.json` — a safe-by-default AWS IoT policy you can attach to a device certificate.
- `python/publisher.py` — a simple simulator that publishes telemetry to AWS IoT Core using X.509 certs (AWS IoT Device SDK v2).
- `python/requirements.txt` — dependencies for the publisher.
- `nodered/flow.json` — Node‑RED flow to subscribe to the same MQTT topic for quick local/edge testing.
- `iot_rule/rule.sql` — the SQL used by the IoT Rule to match telemetry topics.
- `cloudformation/template.yaml` — deploys S3 bucket, Firehose stream, IAM role, and an IoT Topic Rule to push matched MQTT messages to S3.
- `.gitignore` — ignores virtualenvs, certs, and common artifacts.

## Topic & Payload Convention

- **Topic:** `plant/lineA/station1/telemetry`
- **Payload example (JSON):**
```json
{
  "deviceId": "plc-01",
  "ts": 1730361600000,
  "sensors": {
    "temp_c": 72.5,
    "pressure_kpa": 201.2
  }
}
```

## Quick Start

### 0) Prereqs
- An AWS account with permissions to deploy CloudFormation, IoT Core, Firehose, S3, and IAM.
- AWS CLI configured (`aws configure`).
- Python 3.9+ on your machine.
- Node‑RED (optional for local viz).

### 1) Create an AWS IoT Thing, certificates, and attach policy
1. In AWS Console → **IoT Core** → *Manage* → *All devices* → *Things* → **Create**.
2. Create a thing named `plc-01`, **Create certificate**, and **Download**:
   - `certificate.pem.crt`
   - `private.pem.key`
   - `AmazonRootCA1.pem` (from AWS trust store)
3. Copy `policy/aws_iot_policy.json`, create a policy named `scadaStarterDevicePolicy`, and **Attach** policy + certificate to the thing.

> Find your **IoT endpoint** under *Settings* → **Endpoint** (looks like `a1b2c3d4e5f6-ats.iot.<region>.amazonaws.com`).

### 2) Deploy the data landing pipeline
Deploy the CloudFormation stack (creates an S3 bucket, a Firehose delivery stream, an IAM role, and an IoT Topic Rule that targets the stream):

```bash
aws cloudformation deploy   --stack-name scada-aws-starters   --template-file cloudformation/template.yaml   --capabilities CAPABILITY_NAMED_IAM   --parameter-overrides     FirehoseBufferIntervalSeconds=60     FirehoseBufferSizeMB=5
```

Outputs will include the **S3 bucket** and the **Topic Rule name**.

### 3) Run the simulator
Edit `python/publisher.py` to fill in:
- `ENDPOINT` – your AWS IoT Core endpoint
- paths to `ROOT_CA_PATH`, `CERT_PATH`, `KEY_PATH`

Then install deps and run:

```bash
cd python
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python publisher.py
```

### 4) (Optional) Try Node‑RED
- Import `nodered/flow.json` into Node‑RED (Menu → Import → Clipboard).
- Open the MQTT in/out nodes and set the same endpoint, topic, and certificate paths.
- **Deploy** and watch the debug panel + chart.

### 5) Validate data in S3
After the IoT Rule triggers (messages arriving to the topic), you should see objects in the S3 bucket created by the stack (partitioned by time).

## Clean up
```bash
aws cloudformation delete-stack --stack-name scada-aws-starters
# In IoT Core: detach and delete the policy/cert/thing when done.
```

## Security Notes
- The sample policy is intentionally narrow to a single client ID and topic prefix. Adjust to your fleet naming.
- Keep private keys secure. Do **not** commit certs/keys to Git.

## License
MIT — use at your own risk.
