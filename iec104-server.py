
import time
import c104


# =====================================================
# 1. CREATE IEC-104 SERVER
# =====================================================

server = c104.Server(
    ip="127.0.0.1",
    port=2404
)

# Common Address of ASDU (station address)
station = server.add_station(
    common_address=1
)


# =====================================================
# 2. CREATE MEASUREMENT POINT
# =====================================================

# Active power measurement
# IOA = 100
# Type = M_ME_NC_1 (short floating-point measurement)

active_power = station.add_point(
    io_address=100,
    type=c104.Type.M_ME_NC_1,
    report_ms=1000
)

active_power.value = 500.0


# =====================================================
# 3. CREATE COMMAND POINT
# =====================================================

# Active power setpoint
# IOA = 200
# Type = C_SE_NC_1 (short floating-point setpoint)

power_setpoint = station.add_point(
    io_address=200,
    type=c104.Type.C_SE_NC_1
)


# =====================================================
# 4. HANDLE INCOMING SETPOINT COMMAND
# =====================================================

def on_setpoint_received(
    point: c104.Point,
    previous_info: c104.Information,
    message: c104.IncomingMessage
) -> c104.ResponseState:

    print("\n--------------------------------")
    print("IEC-104 COMMAND RECEIVED")
    print("--------------------------------")

    print("Information Object Address:", point.io_address)
    print("Received setpoint:", point.value, "kW")
    print("Previous value:", previous_info.value)
    print("Cause of transmission:", message.cot)

    print("Setpoint accepted by simulated RTU.")

    return c104.ResponseState.SUCCESS


power_setpoint.on_receive(
    callable=on_setpoint_received
)


# =====================================================
# 5. START SERVER
# =====================================================

server.start()

print("================================")
print("IEC-104 SERVER STARTED")
print("IP Address: 127.0.0.1")
print("TCP Port: 2404")
print("Common Address: 1")
print("================================")

print("Waiting for IEC-104 client connection...")

try:
    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopping IEC-104 server...")
    server.stop()
