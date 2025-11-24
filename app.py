import boto3
from decimal import Decimal  # ✅ Import Decimal

# DynamoDB Local se connect (dummy credentials)
dynamodb = boto3.resource(
    'dynamodb',
    endpoint_url='http://localhost:8000',
    aws_access_key_id="fakeMyKeyId",
    aws_secret_access_key="fakeSecretAccessKey",
    region_name='us-east-1'
)

table_name = "SensorData"

def create_table():
    existing_tables = [t.name for t in dynamodb.tables.all()]
    if table_name not in existing_tables:
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[{'AttributeName': 'sensor_id', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'sensor_id', 'AttributeType': 'S'}],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        table.wait_until_exists()
        print("[✅] Table created successfully!")
    else:
        print("[ℹ️] Table already exists.")

def add_data(sensor_id, temperature):
    table = dynamodb.Table(table_name)
    table.put_item(
        Item={
            'sensor_id': sensor_id,
            'temperature': Decimal(str(temperature))  # ✅ Convert float to Decimal
        }
    )
    print(f"[✅] Data added: {sensor_id} → {temperature}°C")

def get_data(sensor_id):
    table = dynamodb.Table(table_name)
    response = table.get_item(Key={'sensor_id': sensor_id})
    print(f"[📊] Fetched Data: {response.get('Item')}")

# MAIN
if __name__ == "__main__":
    print("=== DynamoDB Local Demo ===")
    create_table()
    add_data("sensor-1", 27.5)
    add_data("sensor-2", 30.2)
    add_data("sensor-3", 25.8)
    get_data("sensor-1")
    get_data("sensor-2")
    get_data("sensor-3")
from flask import Flask, request, jsonify

app = Flask(__name__)

# Add sensor data endpoint
@app.route('/add', methods=['POST'])
def add_sensor():
    data = request.get_json()
    sensor_id = data['sensor_id']
    temperature = Decimal(str(data['temperature']))
    table = dynamodb.Table(table_name)
    table.put_item(Item={'sensor_id': sensor_id, 'temperature': temperature})
    return jsonify({'message': f'Data added: {sensor_id} → {temperature}'}), 200

# Get sensor data endpoint
@app.route('/get/<sensor_id>', methods=['GET'])
def get_sensor(sensor_id):
    table = dynamodb.Table(table_name)
    response = table.get_item(Key={'sensor_id': sensor_id})
    item = response.get('Item')
    if item:
        return jsonify(item), 200
    else:
        return jsonify({'message': 'Sensor not found'}), 404

# Flask server run
if __name__ == "__main__":
    print("=== DynamoDB Local Demo ===")
    create_table()
    add_data("sensor-1", 27.5)
    add_data("sensor-2", 30.2)
    add_data("sensor-3", 25.8)
    get_data("sensor-1")
    get_data("sensor-2")
    get_data("sensor-3")

    app.run(port=5000)
