
import time
import c104


# =====================================================
# 1. CREATE IEC-104 CLIENT
# =====================================================

client = c104.Client(
    tick_rate_ms=100,
    command_timeout_ms=5000
)


# =====================================================
# 2. CONNECT TO RTU SERVER
# =====================================================

connection = client.add_connection(
    ip="127.0.0.1",
    port=2404,
    init=c104.Init.INTERROGATION
)


# =====================================================
# 3. DEFINE REMOTE STATION
# =====================================================

station = connection.add_station(
    common_address=1
)


# =====================================================
# 4. CREATE MEASUREMENT POINT
# =====================================================

active_power = station.add_point(
    io_address=100,
    type=c104.Type.M_ME_NC_1
)


# =====================================================
# 5. CREATE SETPOINT COMMAND
# =====================================================

power_setpoint = station.add_point(
    io_address=200,
    type=c104.Type.C_SE_NC_1
)


# =====================================================
# 6. HANDLE RECEIVED MEASUREMENTS
# =====================================================

def on_measurement_received(
    point: c104.Point,
    previous_info: c104.Information,
    message: c104.IncomingMessage
) -> c104.ResponseState:

    print("\nMEASUREMENT RECEIVED FROM RTU")

    print("IOA:", point.io_address)
    print("Active power:", point.value, "kW")
    print("Cause of transmission:", message.cot)

    return c104.ResponseState.SUCCESS


active_power.on_receive(
    callable=on_measurement_received
)


# =====================================================
# 7. START CLIENT
# =====================================================

client.start()

print("IEC-104 client started.")
print("Connecting to RTU...")


try:

    # Wait for connection establishment
    timeout = time.time() + 15

    while not connection.is_connected and time.time() < timeout:
        time.sleep(0.1)

    if not connection.is_connected:
        raise TimeoutError("Could not connect to IEC-104 server.")

    print("IEC-104 connection established!")

    # Allow measurement reception
    time.sleep(3)


    # =================================================
    # 8. SEND ACTIVE POWER SETPOINT
    # =================================================

    print("\nSending active power setpoint: 800 kW")

    power_setpoint.value = 800.0

    success = power_setpoint.transmit(
        cause=c104.Cot.ACTIVATION
    )

    if success:
        print("Setpoint command accepted for transmission.")
    else:
        print("Setpoint command could not be transmitted.")

    # Keep client running to receive further messages
    while True:
        time.sleep(1)


except KeyboardInterrupt:
    print("\nStopping IEC-104 client...")

finally:
    client.stop()
