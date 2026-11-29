
import time
import PowerSystemRepresentation as ps


# ============================================================
# aFLISR CONFIGURATION
# ============================================================

FAULT_CURRENT_THRESHOLD_A = 100.0

POLLING_INTERVAL = 0.5

simulation_time = 0.0

fault_detected = False


# ============================================================
# START aFLISR
# ============================================================

print("\n========================================")
print("aFLISR APPLICATION STARTED")
print("Monitoring power system measurements...")
print("========================================")


try:

    while True:

        # ----------------------------------------------------
        # 1. UPDATE POWER SYSTEM SIMULATION
        # ----------------------------------------------------

        ps.update_simulation(simulation_time)

        # ----------------------------------------------------
        # 2. RETRIEVE SWITCH STATUSES
        # ----------------------------------------------------

        switch_statuses = ps.get_switch_statuses()

        # ----------------------------------------------------
        # 3. RETRIEVE MEASUREMENTS OF ALL LINES
        # ----------------------------------------------------

        line_measurements = ps.get_line_measurements()

        print(f"\n========== SIMULATION TIME: {simulation_time:.1f} s ==========")

        # ----------------------------------------------------
        # 4. DISPLAY MEASUREMENTS OF ALL LINES
        # ----------------------------------------------------

        for line_name, values in line_measurements.items():

            current = values["current_from_a"]
            voltage = values["voltage_to_kv"]

            print(
                f"{line_name:<12} | "
                f"Current: {current:10.2f} A | "
                f"Voltage: {voltage:8.3f} kV"
            )     
        
        # ----------------------------------------------------
        # 5. FAULT DETECTION, ISOLATION AND SERVICE RESTORATION
        # ----------------------------------------------------

        monitored_line = "LineA2A3"

        monitored_current = line_measurements[monitored_line]["current_from_a"]


        if monitored_current > FAULT_CURRENT_THRESHOLD_A and not fault_detected:

            fault_detected = True

            # ====================================================
            # A. FAULT DETECTION
            # ====================================================

            print("\n")
            print("****************************************")
            print("          FAULT DETECTED!")
            print("****************************************")
            print(f"Detected line: {monitored_line}")
            print(f"Measured current: {monitored_current:.2f} A")
            print("Fault type: Suspected overcurrent / short circuit")
            print("****************************************")


            # ====================================================
            # B. FAULT ISOLATION
            # ====================================================

            print("\n========== FAULT ISOLATION ==========")

            print("aFLISR: Sending isolation commands...")

            # Open main switch of Substation A
            ps.set_switch_status("SW_MAIN_SSA", False)

            # Open downstream switch at BusA3
            ps.set_switch_status("SWA2A3_2", False)

            if ps.fault_state["isolated"]:

                print("\n========== FAULT ISOLATED ==========")
                print("Faulty line: LineA2A3")
                print("Faulty section has been disconnected.")


            # ====================================================
            # C. LOAD STATUS AFTER FAULT ISOLATION
            # ====================================================

            print("\n========== LOAD STATUS AFTER ISOLATION ==========")

            load_statuses = ps.get_load_statuses()

            for load_name, data in load_statuses.items():

                print(
                    f"{load_name:<12} | "
                    f"Bus: {data['bus']:<6} | "
                    f"Voltage: {data['voltage_kv']:8.3f} kV | "
                    f"Status: {data['status']}"
                )


            # ====================================================
            # D. SERVICE RESTORATION - RESTORE DSA3
            # ====================================================

            print("\n========== SERVICE RESTORATION ==========")

            print("\naFLISR: Restoring DSA3 from Substation B...")

            # Connect Feeder B to the tie connection
            ps.set_switch_status("SWB3AB_1", True)

            ps.set_switch_status("SW_Tie", True)

            # Connect the tie line to Feeder A
            ps.set_switch_status("SWA3AB_2", True)

            ps.set_switch_status("SWA3AB_1", True)

            print("\nDSA3 has been connected to Substation B.")


            # ====================================================
            # E. SERVICE RESTORATION - RESTORE DSA1 AND DSA2
            # ====================================================

            print("\naFLISR: Restoring DSA1 and DSA2 from Substation A...")

            # Reconnect Substation A to its feeder
            ps.set_switch_status("SW_MAIN_SSA", True)

            # SWA2A3_2 remains OPEN to keep the fault isolated

            print("\nDSA1 and DSA2 have been restored from Substation A.")


            # ====================================================
            # F. FINAL SWITCH STATUS
            # ====================================================

            print("\n========== FINAL SWITCH STATUSES ==========")

            updated_switch_statuses = ps.get_switch_statuses()

            for switch_name, status in updated_switch_statuses.items():

                print(
                    f"{switch_name:<15} : "
                    f"{'CLOSED' if status else 'OPEN'}"
                )


            # ====================================================
            # G. LOAD STATUS AFTER SERVICE RESTORATION
            # ====================================================

            print("\n========== LOAD STATUS AFTER SERVICE RESTORATION ==========")

            load_statuses = ps.get_load_statuses()

            for load_name, data in load_statuses.items():

                print(
                    f"{load_name:<12} | "
                    f"Bus: {data['bus']:<6} | "
                    f"Voltage: {data['voltage_kv']:8.3f} kV | "
                    f"Status: {data['status']}"
                )


            print("\n****************************************")
            print("       SERVICE RESTORATION COMPLETED")
            print("****************************************")


        # ----------------------------------------------------
        # 6. WAIT FOR NEXT MEASUREMENT
        # ----------------------------------------------------

        time.sleep(POLLING_INTERVAL)

        simulation_time += POLLING_INTERVAL


except KeyboardInterrupt:

    print("\naFLISR application stopped.")
