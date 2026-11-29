import PowerSystemRepresentation as ps


# ============================================================
# GET SWITCH STATUSES
# ============================================================

switch_statuses = ps.get_switch_statuses()

print("\n========== SWITCH STATUSES ==========")

for switch_name, status in switch_statuses.items():

    print(switch_name, ":", "Closed" if status else "Open")


# ============================================================
# GET LINE MEASUREMENTS
# ============================================================

line_measurements = ps.get_line_measurements()

print("\n========== LINE MEASUREMENTS ==========")

for line_name, measurements in line_measurements.items():

    print(f"\n{line_name}")

    print("Voltage From:", measurements["voltage_from_kv"], "kV")
    print("Voltage To:", measurements["voltage_to_kv"], "kV")

    print("Current From:", measurements["current_from_a"], "A")
    print("Current To:", measurements["current_to_a"], "A")

    print("Loading:", measurements["loading_percent"], "%")
