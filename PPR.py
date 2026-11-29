
import pandapower as pp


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

pp.create_ext_grid(net,bus=Bus_HV_A,vm_pu=1.0,name="External_Grid_A")
pp.create_ext_grid(net,bus=Bus_HV_B,vm_pu=1.0,name="External_Grid_B")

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
# FUNCTIONS FOR ACCESSING POWER SYSTEM INFORMATION
# ============================================================

def run_power_flow():
    """
    Execute power flow and update electrical measurements.
    """
    pp.runpp(net)
    print("\n========== 1. NETWORK SUMMARY ==========")
    print("Number of buses:", len(net.bus))
    print("Number of lines:", len(net.line))
    print("Number of transformers:", len(net.trafo))
    print("Number of external grids:", len(net.ext_grid))
    print("Number of switches:", len(net.switch))
    print("Number of loads:", len(net.load))


def get_switch_statuses():
    """
    Return the status of all switches.
    True  = Closed
    False = Open
    """

    switch_statuses = {}

    for idx, switch in net.switch.iterrows():

        switch_name = switch["name"]
        status = bool(switch["closed"])

        switch_statuses[switch_name] = status

    return switch_statuses


def get_line_measurements():
    """
    Return voltage, current and loading measurements
    for all lines.
    """

    run_power_flow()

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

        # Line currents in A
        i_from = net.res_line.at[idx, "i_from_ka"] * 1000
        i_to = net.res_line.at[idx, "i_to_ka"] * 1000

        # Line loading in %
        loading = net.res_line.at[idx, "loading_percent"]

        line_measurements[line_name] = {
            "voltage_from_kv": v_from,
            "voltage_to_kv": v_to,
            "current_from_a": i_from,
            "current_to_a": i_to,
            "loading_percent": loading
        }

    return line_measurements
