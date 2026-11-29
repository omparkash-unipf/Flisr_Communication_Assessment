# aFLISR_Communication_Assessment
The repo contains all the codes and information which are used for communication assessment of FLISR (fault location isolation service restoration) application in power systems.

## Network Topology and Naming Convention

The distribution network is modelled as a simplified 20 kV medium-voltage (MV) network supplied by two substations (SS A and SS B). Each substation supplies three distribution stations through a radial feeder. The two feeders are interconnected through a normally open tie connection at distribution station DS AB.

To ensure consistency and readability throughout the implementation, a systematic naming convention is used for all buses, lines and switches.

### 1. Network Summary
- **Number of transformers:** `2`
- **Number of external grids:** `2`
- **Number of buses:** `11`
- **Number of lines:** `8`
- **Number of switches:** `16`

### 2. Bus Naming Convention

Each bus represents an electrical connection point in the distribution network.

| Bus Name | Description |
|---|---|
| `BusA` | 20 kV busbar at substation SS A, below the 110/20 kV transformer |
| `BusA1` | Busbar at distribution station DS A1 |
| `BusA2` | Busbar at distribution station DS A2 |
| `BusA3` | Busbar at distribution station DS A3 |
| `BusB` | 20 kV busbar at substation SS B, below the 110/20 kV transformer |
| `BusB1` | Busbar at distribution station DS B1 |
| `BusB2` | Busbar at distribution station DS B2 |
| `BusB3` | Busbar at distribution station DS B3 |
| `BusAB` | Busbar at the interconnection point at distribution station DS AB |

### 3. Line Naming Convention

Each line connects two buses. Its name indicates the buses at both ends of the line.

| Line Name | Connection |
|---|---|
| `LineAA1` | `BusA` – `BusA1` |
| `LineA1A2` | `BusA1` – `BusA2` |
| `LineA2A3` | `BusA2` – `BusA3` |
| `LineBB1` | `BusB` – `BusB1` |
| `LineB1B2` | `BusB1` – `BusB2` |
| `LineB2B3` | `BusB2` – `BusB3` |
| `LineA3AB` | `BusA3` – `BusAB` |
| `LineB3AB` | `BusB3` – `BusAB` |

### 4. Switch Naming Convention

Switch names indicate their location in the network and the connection they control.

For line sections with switches at both ends, the suffix `_1` identifies the switch on the upstream side, while `_2` identifies the switch on the downstream side.

#### Feeder A – Substation SS A

| Switch Name | Location |
|---|---|
| `SW_MAIN_SSA` | Between `BusA` and `BusA1`, at the substation main-switch position |
| `SWAA1_2` | Between `BusA` and `BusA1`, on the downstream side |
| `SWA1A2_1` | Between `BusA1` and `BusA2`, on the upstream side |
| `SWA1A2_2` | Between `BusA1` and `BusA2`, on the downstream side |
| `SWA2A3_1` | Between `BusA2` and `BusA3`, on the upstream side |
| `SWA2A3_2` | Between `BusA2` and `BusA3`, on the downstream side |
| `SWA3AB_1` | Between `BusA3` and `BusAB`, on the upstream side |
| `SW_A3AB_2` | Between `BusA3` and `BusAB` on the downstream side|

#### Feeder B – Substation SS B

| Switch Name | Location |
|---|---|
| `SW_MAIN_SSB` | Between `BusB` and `BusB1`, at the substation main-switch position |
| `SWBB1_2` | Between `BusB` and `BusB1`, on the downstream side |
| `SWB1B2_1` | Between `BusB1` and `BusB2`, on the upstream side |
| `SWB1B2_2` | Between `BusB1` and `BusB2`, on the downstream side |
| `SWB2B3_1` | Between `BusB2` and `BusB3`, on the upstream side |
| `SWB2B3_2` | Between `BusB2` and `BusB3`, on the downstream side |
| `SWB3AB_1` | Between `BusB3` and `BusAB`, on the upstream side |

#### Tie Switches
| Switch Name | Location |
|---|---|
| `SW_Tie` | Tie connection between `BusB3` and `BusAB`, on the B side (downstream side) |

### 5. Initial Switching Configuration

Under normal operating conditions, both feeders operate independently, and the tie connection is normally open.

- `SW_MAIN_SSA`: Closed
- `SWAA1_2`: Closed
- `SW_MAIN_SSB`: Closed
- `SWBB1_2`: Closed
- All other feeder switches: Closed
- `SWA3AB_1`, `SWA3AB_2`, `SWB3AB_1`, `SWB3AB_2`: Open
- `SW_Tie`: Open

The tie connection between the two feeders is used during the fault isolation and service restoration process.

### 6. Naming Convention Summary

The following naming principles are used throughout the implementation:

- **Buses:** `BusA`, `BusA1`, `BusB`, etc.
- **Lines:** `Line` followed by the names of the connected buses.
- **Main switches:** `SW_MAIN_SSA` and `SW_MAIN_SSB`.
- **Feeder switches:** Named according to the connected bus sections, with `_1` and `_2` identifying the upstream and downstream positions.
- **Tie switch:** SW_Tie

These names are consistently used in the Pandapower network model, fault detection logic, switching algorithm and electrical measurement functions.
