
import pandapower as pp
from pandapower.topology import unsupplied_buses


# ============================================================
# 1. NETWORK CREATION
# ============================================================

def create_network():

    net = pp.create_empty_network(name="aFLISR_Distribution_Network")

    # --------------------------------------------------------
    # Substation buses
    # --------------------------------------------------------

    bus_SSA = pp.create_bus(net, vn_kv=20.0, name="SSA")
    bus_SSB = pp.create_bus(net, vn_kv=20.0, name="SSB")

    # External grids
    pp.create_ext_grid(
        net, bus=bus_SSA, vm_pu=1.0,
        s_sc_max_mva=500.0, rx_max=0.1, name="Grid_SSA"
    )

    pp.create_ext_grid(
        net, bus=bus_SSB, vm_pu=1.0,
        s_sc_max_mva=500.0, rx_max=0.1, name="Grid_SSB"
    )

    # --------------------------------------------------------
    # Feeder buses - Substation A
    # --------------------------------------------------------

    bus_DSA1 = pp.create_bus(net, vn_kv=20.0, name="DSA1")
    bus_DSA2 = pp.create_bus(net, vn_kv=20.0, name="DSA2")
    bus_DSA3 = pp.create_bus(net, vn_kv=20.0, name="DSA3")

    # --------------------------------------------------------
    # Feeder buses - Substation B
    # --------------------------------------------------------

    bus_DSB1 = pp.create_bus(net, vn_kv=20.0, name="DSB1")
    bus_DSB2 = pp.create_bus(net, vn_kv=20.0, name="DSB2")
    bus_DSB3 = pp.create_bus(net, vn_kv=20.0, name="DSB3")

    # --------------------------------------------------------
    # Tie-switch buses
    # --------------------------------------------------------

    bus_TIE_A = pp.create_bus(net, vn_kv=20.0, name="TIE_A")
    bus_TIE_B = pp.create_bus(net, vn_kv=20.0, name="TIE_B")


    # ========================================================
    # 2. LINES - SUBSTATION A
    # ========================================================

    line_parameters = {
        "length_km": 1.0,
        "r_ohm_per_km": 0.1, # Resistance of the lines
        "x_ohm_per_km": 0.1, # Inductance of the lines
        "c_nf_per_km": 10, # Capacitance of the lines
        "max_i_ka": 0.4
    }

    line_DSA0 = pp.create_line_from_parameters(
        net, bus_SSA, bus_DSA1, **line_parameters, name="Line_DSA0"
    )

    line_DSA1 = pp.create_line_from_parameters(
        net, bus_DSA1, bus_DSA2, **line_parameters, name="Line_DSA1"
    )

    line_DSA2 = pp.create_line_from_parameters(
        net, bus_DSA2, bus_DSA3, **line_parameters, name="Line_DSA2"
    )

    line_DSA3 = pp.create_line_from_parameters(
        net, bus_DSA3, bus_TIE_A, **line_parameters, name="Line_DSA3"
    )


    # ========================================================
    # 3. LINES - SUBSTATION B
    # ========================================================

    line_DSB0 = pp.create_line_from_parameters(
        net, bus_SSB, bus_DSB1, **line_parameters, name="Line_DSB0"
    )

    line_DSB1 = pp.create_line_from_parameters(
        net, bus_DSB1, bus_DSB2, **line_parameters, name="Line_DSB1"
    )

    line_DSB2 = pp.create_line_from_parameters(
        net, bus_DSB2, bus_DSB3, **line_parameters, name="Line_DSB2"
    )

    line_DSB3 = pp.create_line_from_parameters(
        net, bus_DSB3, bus_TIE_B, **line_parameters, name="Line_DSB3"
    )


    # ========================================================
    # 4. SWITCHES
    # ========================================================

    # Substation A
    pp.create_switch(net, bus_SSA, line_DSA0, et="l",
                     closed=True, type="L", name="SW_MAIN_SSA")

    pp.create_switch(net, bus_DSA1, line_DSA0, et="l",
                     closed=True, type="L", name="SW_DSA1")

    pp.create_switch(net, bus_DSA2, line_DSA1, et="l",
                     closed=True, type="L", name="SW_DSA2")

    pp.create_switch(net, bus_DSA3, line_DSA2, et="l",
                     closed=True, type="L", name="SW_DSA3")

    # Substation B
    pp.create_switch(net, bus_SSB, line_DSB0, et="l",
                     closed=True, type="L", name="SW_MAIN_SSB")

    pp.create_switch(net, bus_DSB1, line_DSB0, et="l",
                     closed=True, type="L", name="SW_DSB1")

    pp.create_switch(net, bus_DSB2, line_DSB1, et="l",
                     closed=True, type="L", name="SW_DSB2")

    pp.create_switch(net, bus_DSB3, line_DSB2, et="l",
                     closed=True, type="L", name="SW_DSB3")

    # Normally-open tie switch
    pp.create_switch(net, bus_TIE_A, bus_TIE_B, et="b",
                     closed=False, type="L", name="SW_TIE")


    # ========================================================
    # 5. LOADS
    # ========================================================

    loads = {
        "Load_DSA1": (bus_DSA1, 1.0),
        "Load_DSA2": (bus_DSA2, 1.5),
        "Load_DSA3": (bus_DSA3, 2.0),
        "Load_DSB1": (bus_DSB1, 1.0),
        "Load_DSB2": (bus_DSB2, 1.5),
        "Load_DSB3": (bus_DSB3, 2.0)
    }

    for load_name, (bus, p_mw) in loads.items():

        pp.create_load(
            net,
            bus=bus,
            p_mw=p_mw,
            q_mvar=0.0,
            name=load_name
        )

    return net


# Create the network once when this module is imported
net = create_network()


# ============================================================
# 6. POWER FLOW CALCULATION
# ============================================================

def run_power_flow(network=None):

    if network is None:
        network = net

    pp.runpp(network)

    return network.converged


# ============================================================
# 7. MEASUREMENT COLLECTION
# ============================================================

def get_measurements(network=None):

    if network is None:
        network = net

    if not network.converged:
        run_power_flow(network)

    measurements = {
        "bus_voltage": {},
        "line_current": {},
        "line_loading": {},
        "switch_status": {},
        "load_status": {}
    }

    # Bus voltage measurements
    for index, bus in network.bus.iterrows():

        measurements["bus_voltage"][bus["name"]] = {
            "voltage_pu": float(network.res_bus.at[index, "vm_pu"]),
            "voltage_kv": float(
                network.res_bus.at[index, "vm_pu"] * bus["vn_kv"]
            )
        }

    # Line current and loading measurements
    for index, line in network.line.iterrows():

        measurements["line_current"][line["name"]] = float(
            network.res_line.at[index, "i_ka"]
        )

        measurements["line_loading"][line["name"]] = float(
            network.res_line.at[index, "loading_percent"]
        )

    # Switch status measurements
    for _, switch in network.switch.iterrows():

        measurements["switch_status"][switch["name"]] = (
            "CLOSED" if bool(switch["closed"]) else "OPEN"
        )

    # Load supply status
    unsupplied = unsupplied_buses(network)

    for _, load in network.load.iterrows():

        if load["bus"] in unsupplied:
            status = "DE-ENERGIZED"
        else:
            status = "ENERGIZED"

        measurements["load_status"][load["name"]] = status

    return measurements


# ============================================================
# 8. SWITCH CONTROL
# ============================================================

def operate_switch(switch_name, command, network=None):

    if network is None:
        network = net

    command = command.upper()

    if command not in ["OPEN", "CLOSE"]:
        raise ValueError("Command must be OPEN or CLOSE.")

    matching_switches = network.switch.index[
        network.switch["name"] == switch_name
    ]

    if len(matching_switches) == 0:
        raise ValueError(f"Switch not found: {switch_name}")

    switch_index = matching_switches[0]

    network.switch.at[switch_index, "closed"] = (
        command == "CLOSE"
    )

    print(f"{switch_name}: {command}")

    # Update electrical network results after switching
    run_power_flow(network)

    return True


# ============================================================
# 9. INITIALIZATION
# ============================================================

if __name__ == "__main__":

    run_power_flow()

    print("\nInitial Power System Measurements:")

    initial_measurements = get_measurements()

    for measurement_type, values in initial_measurements.items():

        print(f"\n{measurement_type.upper()}")

        for equipment, value in values.items():
            print(f"{equipment}: {value}")
