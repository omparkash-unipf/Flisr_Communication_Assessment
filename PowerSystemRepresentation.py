
import pandapower as pp
import math
import pandapower.shortcircuit as sc


# Network creation

net = pp.create_empty_network(name="20kV_MV_Distribution_Network")

# ============================================================
# Buses Creation
# ============================================================

# 110 kV buses at the high-voltage side of the transformers
Bus_HV_A = pp.create_bus(net, vn_kv=110, name="Bus_HV_A")
Bus_HV_B = pp.create_bus(net, vn_kv=110, name="Bus_HV_B")

# 20 kV buses at substations
BusA = pp.create_bus(net, vn_kv=20, name="BusA")
BusB = pp.create_bus(net, vn_kv=20, name="BusB")

# Feeder A buses
BusA1 = pp.create_bus(net, vn_kv=20, name="BusA1")
BusA2 = pp.create_bus(net, vn_kv=20, name="BusA2")
BusA3 = pp.create_bus(net, vn_kv=20, name="BusA3")

# Feeder B buses
BusB1 = pp.create_bus(net, vn_kv=20, name="BusB1")
BusB2 = pp.create_bus(net, vn_kv=20, name="BusB2")
BusB3 = pp.create_bus(net, vn_kv=20, name="BusB3")

# Tie connection bus
BusAB = pp.create_bus(net, vn_kv=20, name="BusAB")


# ============================================================
# External grid creation
# ============================================================

pp.create_ext_grid(net,bus=Bus_HV_A,vm_pu=1.0,s_sc_max_mva=1000,rx_max=0.1,name="External_Grid_A")
pp.create_ext_grid(net,bus=Bus_HV_B,vm_pu=1.0,s_sc_max_mva=1000,rx_max=0.1,name="External_Grid_B")

# ============================================================
# creating transformers
# ============================================================

trafo_A = pp.create_transformer_from_parameters(
    net,
    hv_bus=Bus_HV_A,
    lv_bus=BusA,
    sn_mva=25,
    vn_hv_kv=110,
    vn_lv_kv=20,
    vk_percent=12,
    vkr_percent=0.3,
    pfe_kw=30,
    i0_percent=0.1,
    shift_degree=0,
    name="Trafo_A"
)

trafo_B = pp.create_transformer_from_parameters(
    net,
    hv_bus=Bus_HV_B,
    lv_bus=BusB,
    sn_mva=25,
    vn_hv_kv=110,
    vn_lv_kv=20,
    vk_percent=12,
    vkr_percent=0.3,
    pfe_kw=30,
    i0_percent=0.1,
    shift_degree=0,
    name="Trafo_B"
)


# Function to create lines

def create_network_line(from_bus, to_bus, line_name):

    return pp.create_line_from_parameters(
        net,
        from_bus=from_bus,
        to_bus=to_bus,
        length_km=1.0,
        r_ohm_per_km=0.1,
        x_ohm_per_km=0.1,
        c_nf_per_km=10,
        max_i_ka=0.4,
        name=line_name
    )


# Creating Feeder lines for section A

LineAA1 = create_network_line(BusA, BusA1, "LineAA1")
LineA1A2 = create_network_line(BusA1, BusA2, "LineA1A2")
LineA2A3 = create_network_line(BusA2, BusA3, "LineA2A3")

# Creating Feeder lines for section A

LineBB1 = create_network_line(BusB, BusB1, "LineBB1")
LineB1B2 = create_network_line(BusB1, BusB2, "LineB1B2")
LineB2B3 = create_network_line(BusB2, BusB3, "LineB2B3")

# Creating lines for Tie connection

LineA3AB = create_network_line(BusA3, BusAB, "LineA3AB")
LineB3AB = create_network_line(BusB3, BusAB, "LineB3AB")


# Function to create switches

def create_line_switch(bus, line, switch_name, closed=True):
    return pp.create_switch(
        net,
        bus=bus,
        element=line,
        et="l",
        closed=closed,
        type="CB",
        name=switch_name
    )

# ============================================================
# Creating switches
# ============================================================

# Between BusA and BusA1
SW_MAIN_SSA = create_line_switch(BusA, LineAA1, "SW_MAIN_SSA")
SWAA1_2 = create_line_switch(BusA1, LineAA1, "SWAA1_2")

# Between BusA1 and BusA2
SWA1A2_1 = create_line_switch(BusA1, LineA1A2, "SWA1A2_1")
SWA1A2_2 = create_line_switch(BusA2, LineA1A2, "SWA1A2_2")

# Between BusA2 and BusA3
SWA2A3_1 = create_line_switch(BusA2, LineA2A3, "SWA2A3_1")
SWA2A3_2 = create_line_switch(BusA3, LineA2A3, "SWA2A3_2")

# Between BusA3 and BusAB
SWA3AB_1 = create_line_switch(BusA3, LineA3AB, "SWA3AB_1", closed=False)
SWA3AB_2 = create_line_switch(BusAB, LineA3AB, "SWA3AB_2", closed=False)

# Feeder switches

# Between BusB and BusB1
SW_MAIN_SSB = create_line_switch(BusB, LineBB1, "SW_MAIN_SSB")
SWBB1_2 = create_line_switch(BusB1, LineBB1, "SWBB1_2")

# Between BusB1 and BusB2
SWB1B2_1 = create_line_switch(BusB1, LineB1B2, "SWB1B2_1")
SWB1B2_2 = create_line_switch(BusB2, LineB1B2, "SWB1B2_2")

# Between BusB2 and BusB3
SWB2B3_1 = create_line_switch(BusB2, LineB2B3, "SWB2B3_1")
SWB2B3_2 = create_line_switch(BusB3, LineB2B3, "SWB2B3_2")

# Between BusA3 and BusAB
SWB3AB_1 = create_line_switch(BusB3, LineB3AB, "SWB3AB_1", closed=False)
# Creating Tie Switch

SW_Tie =   create_line_switch(BusAB, LineB3AB, "SW_Tie", closed=False)


# ============================================================
# CREATING DISTRIBUTION LOADS
# ============================================================

# Feeder A loads

Load_DSA1 = pp.create_load(net,bus=BusA1,p_mw=0.30,q_mvar=0.0986,name="Load_DSA1")
Load_DSA2 = pp.create_load(net,bus=BusA2,p_mw=0.40,q_mvar=0.1315,name="Load_DSA2")
Load_DSA3 = pp.create_load(net,bus=BusA3,p_mw=0.50,q_mvar=0.1644,name="Load_DSA3")

# Feeder B loads
Load_DSB1 = pp.create_load(net,bus=BusB1,p_mw=0.30,q_mvar=0.0986,name="Load_DSB1")
Load_DSB2 = pp.create_load(net,bus=BusB2,p_mw=0.40,q_mvar=0.1315,name="Load_DSB2")
Load_DSB3 = pp.create_load(net,bus=BusB3,p_mw=0.50,q_mvar=0.1644,name="Load_DSB3")


# ============================================================
# TIME-VARYING LOAD MODEL
# ============================================================

# Store the initial load values
base_loads = {
    Load_DSA1: (0.30, 0.0986),
    Load_DSA2: (0.40, 0.1315),
    Load_DSA3: (0.50, 0.1644),
    Load_DSB1: (0.30, 0.0986),
    Load_DSB2: (0.40, 0.1315),
    Load_DSB3: (0.50, 0.1644)
}


def update_loads(t):
    """
    Update load consumption over simulation time.

    Small variations are introduced to represent
    changing power consumption.
    """

    for load_id, (base_p, base_q) in base_loads.items():

        # Small, smooth variation between approximately -2% and +2%
        variation = 1 + 0.02 * math.sin(2 * math.pi * t / 60 + load_id)

        net.load.at[load_id, "p_mw"] = base_p * variation
        net.load.at[load_id, "q_mvar"] = base_q * variation




# ============================================================
# SIMULATION AND FAULT CONFIGURATION
# ============================================================

FAULT_TIME = 5.0

fault_state = {
    "active": False,
    "current_a": 0.0,
    "isolated": False
}


# ============================================================
# 1. UPDATE POWER SYSTEM SIMULATION
# ============================================================

def update_simulation(sim_time):
    """
    Run normal power flow continuously.
    Introduce a three-phase short circuit at BusA3
    after FAULT_TIME seconds.
    """

    # Calculate normal power flow
    pp.runpp(net)

    # Introduce fault only once
    if sim_time >= FAULT_TIME and not fault_state["active"]:

        print("\n========================================")
        print("SHORT CIRCUIT INTRODUCED AT LINEA2A3")
        print("========================================")

        # Three-phase short circuit at BusA3
        # This represents a fault at the BusA3 end
        # of LineA2A3.

        sc.calc_sc(
            net,
            bus=BusA3,
            fault="3ph",
            case="max"
        )

        # Retrieve initial symmetrical short-circuit current
        fault_current_ka = net.res_bus_sc.at[BusA3, "ikss_ka"]

        fault_state["current_a"] = fault_current_ka * 1000
        fault_state["active"] = True

        print(
            f"Calculated short-circuit current: "
            f"{fault_state['current_a']:.2f} A"
        )


# ============================================================
# 2. GET SWITCH STATUSES
# ============================================================

def get_switch_statuses():

    switch_statuses = {}

    for idx, switch in net.switch.iterrows():

        switch_name = switch["name"]
        status = bool(switch["closed"])

        switch_statuses[switch_name] = status

    return switch_statuses


# ============================================================
#  SWITCH CONTROL FUNCTION: This function takes the control command from aFLISR.py python code to control the switches.
# ============================================================

def set_switch_status(switch_name, closed):
    """
    Open or close a switch by its name.

    closed=True  -> Close switch
    closed=False -> Open switch
    """

    matching_switches = net.switch.index[
        net.switch["name"] == switch_name
    ]

    if len(matching_switches) == 0:
        raise ValueError(f"Switch not found: {switch_name}")

    switch_idx = matching_switches[0]

    net.switch.at[switch_idx, "closed"] = closed

    print(
        f"Switch {switch_name} "
        f"{'CLOSED' if closed else 'OPENED'}"
    )

    # Mark fault as isolated after both required switches are open
    if fault_state["active"]:

        main_switch_open = not bool(
            net.switch.loc[
                net.switch["name"] == "SW_MAIN_SSA", "closed"
            ].iloc[0]
        )

        downstream_switch_open = not bool(
            net.switch.loc[
                net.switch["name"] == "SWA2A3_2", "closed"
            ].iloc[0]
        )

        if main_switch_open and downstream_switch_open:
            fault_state["isolated"] = True

    # Recalculate the network after switching
    pp.runpp(net)

# ============================================================
# 3. GET LINE MEASUREMENTS
# ============================================================

def get_line_measurements():
    """
    Return voltage and current measurements for all lines.

    When the fault is active, the calculated fault current
    is exposed as the current on LineA2A3.
    """

    line_measurements = {}

    for idx, line in net.line.iterrows():

        line_name = line["name"]

        from_bus = line["from_bus"]
        to_bus = line["to_bus"]

        # Bus voltages in kV
        v_from = (
            net.res_bus.at[from_bus, "vm_pu"]
            * net.bus.at[from_bus, "vn_kv"]
        )

        v_to = (
            net.res_bus.at[to_bus, "vm_pu"]
            * net.bus.at[to_bus, "vn_kv"]
        )

        # Normal line currents in A
        i_from = net.res_line.at[idx, "i_from_ka"] * 1000
        i_to = net.res_line.at[idx, "i_to_ka"] * 1000

        # Override LineA2A3 current when fault is active
        if (line_name == "LineA2A3" and fault_state["active"] and not fault_state["isolated"]):

            i_from = fault_state["current_a"]
            i_to = fault_state["current_a"]

        loading = net.res_line.at[idx, "loading_percent"]

        line_measurements[line_name] = {
            "voltage_from_kv": v_from,
            "voltage_to_kv": v_to,
            "current_from_a": i_from,
            "current_to_a": i_to,
            "loading_percent": loading,
            "fault_active": fault_state["active"]
            if line_name == "LineA2A3" else False
        }

    return line_measurements


# ============================================================
# 4. GET LOAD ENERGIZATION STATUSES
# ============================================================

def get_load_statuses():
    """
    Return the energization status of all distribution loads.
    A load is energized if its bus has a valid voltage.
    """

    # Update power-flow results after switching operations
    pp.runpp(net)

    load_statuses = {}

    for idx, load in net.load.iterrows():

        load_name = load["name"]
        bus = load["bus"]

        bus_name = net.bus.at[bus, "name"]

        voltage_pu = net.res_bus.at[bus, "vm_pu"]

        # Check whether the bus is energized
        if voltage_pu == voltage_pu and voltage_pu > 0.1:

            status = "Energized"

        else:

            status = "De-energized"

        voltage_kv = (
            voltage_pu * net.bus.at[bus, "vn_kv"]
            if voltage_pu == voltage_pu else 0.0
        )

        load_statuses[load_name] = {
            "bus": bus_name,
            "p_mw": load["p_mw"],
            "q_mvar": load["q_mvar"],
            "voltage_kv": voltage_kv,
            "status": status
        }

    return load_statuses
