
import asyncio
import argparse
import random
import time


class IEC104TelemetryServer:
    """Expose voltage/current measurements as IEC 60870-5-104 points.

    This process acts as the controlled station (IEC-104 server/RTU); a SCADA
    client connects to it on TCP port 2404. Install the optional dependency
    with ``python -m pip install c104``.
    """

    def __init__(self, ip="127.0.0.1", port=2404, common_address=1):
        try:
            import c104
        except ImportError as exc:
            raise ImportError(
                "IEC-104 support requires the optional 'c104' package. "
                "Install it with: python -m pip install c104"
            ) from exc

        self.c104 = c104
        self.server = c104.Server(ip=ip, port=port)
        self.station = self.server.add_station(common_address=common_address)
        self.points = {}
        self._add_measurement_point("bus_voltage", "voltage_kv", 1000)
        self._add_measurement_point("line_current", None, 2000)

    def _add_measurement_point(self, category, field, first_ioa):
        """Create a point per equipment item, assigning IOAs in name order."""
        self.points[category] = {}
        names = ("SSA", "SSB", "DSA1", "DSA2", "DSA3", "DSB1", "DSB2", "DSB3", "TIE_A", "TIE_B") if category == "bus_voltage" else (
            "Line_DSA0", "Line_DSA1", "Line_DSA2", "Line_DSA3",
            "Line_DSB0", "Line_DSB1", "Line_DSB2", "Line_DSB3",
        )
        for offset, name in enumerate(names):
            ioa = first_ioa + offset
            point = self.station.add_point(
                io_address=ioa,
                type=self.c104.Type.M_ME_NC_1,
                report_ms=0,
            )
            if point is None:
                raise RuntimeError(f"Could not create IEC-104 point for {name}")
            self.points[category][name] = (point, field)

    def start(self):
        """Start listening for IEC-104 client connections."""
        self.server.start()

    def stop(self):
        """Stop the IEC-104 server."""
        self.server.stop()

    def publish(self, measurements):
        """Publish one measurement snapshot; return the IOAs accepted to send."""
        transmitted = []
        for category, equipment_points in self.points.items():
            values = measurements.get(category, {})
            for name, (point, field) in equipment_points.items():
                if name not in values:
                    continue
                value = values[name]
                if field is not None:
                    if not isinstance(value, dict) or field not in value:
                        continue
                    value = value[field]
                point.value = float(value)
                if point.transmit(cause=self.c104.Cot.SPONTANEOUS):
                    transmitted.append(point.io_address)
        return transmitted


class CommunicationChannel:

    def __init__(
        self,
        latency_ms=50.0,
        jitter_ms=0.0,
        packet_loss=0.0,
        random_seed=None
    ):

        # Communication parameters
        self.latency_ms = latency_ms
        self.jitter_ms = jitter_ms
        self.packet_loss = packet_loss

        # Random generator for reproducible experiments
        self.random_generator = random.Random(random_seed)

        # Communication interruption
        self.outage_until = 0.0

        # Communication statistics
        self.statistics = {
            "messages_sent": 0,
            "messages_delivered": 0,
            "messages_lost": 0,
            "messages_during_outage": 0,
            "total_delay_ms": 0.0
        }

        self._validate_parameters()


    # ========================================================
    # 1. PARAMETER VALIDATION
    # ========================================================

    def _validate_parameters(self):

        if self.latency_ms < 0:
            raise ValueError("Latency cannot be negative.")

        if self.jitter_ms < 0:
            raise ValueError("Jitter cannot be negative.")

        if self.packet_loss < 0 or self.packet_loss > 1:
            raise ValueError("Packet loss must be between 0 and 1.")


    # ========================================================
    # 2. UPDATE COMMUNICATION PARAMETERS
    # ========================================================

    def configure(
        self,
        latency_ms=None,
        jitter_ms=None,
        packet_loss=None
    ):

        if latency_ms is not None:
            self.latency_ms = latency_ms

        if jitter_ms is not None:
            self.jitter_ms = jitter_ms

        if packet_loss is not None:
            self.packet_loss = packet_loss

        self._validate_parameters()


    # ========================================================
    # 3. CALCULATE MESSAGE DELAY
    # ========================================================

    def calculate_delay(self):

        jitter = self.random_generator.uniform(
            -self.jitter_ms,
            self.jitter_ms
        )

        delay_ms = max(0.0, self.latency_ms + jitter)

        return delay_ms


    # ========================================================
    # 4. SIMULATE COMMUNICATION INTERRUPTION
    # ========================================================

    def trigger_outage(self, duration_s):

        if duration_s <= 0:
            raise ValueError("Outage duration must be positive.")

        self.outage_until = max(
            self.outage_until,
            time.monotonic() + duration_s
        )

        print(
            f"Communication interruption activated "
            f"for {duration_s:.2f} seconds."
        )


    # ========================================================
    # 5. MESSAGE TRANSMISSION
    # ========================================================

    async def transmit(self, message):

        self.statistics["messages_sent"] += 1

        # Check whether communication is interrupted
        if time.monotonic() < self.outage_until:

            self.statistics["messages_during_outage"] += 1

            return None

        # Simulate application-message loss
        if self.random_generator.random() < self.packet_loss:

            self.statistics["messages_lost"] += 1

            return None

        # Calculate latency and jitter
        delay_ms = self.calculate_delay()

        # Wait for message delivery
        await asyncio.sleep(delay_ms / 1000.0)

        # Record successful delivery
        self.statistics["messages_delivered"] += 1

        self.statistics["total_delay_ms"] += delay_ms

        return message


    # ========================================================
    # 6. COMMUNICATION STATISTICS
    # ========================================================

    def get_statistics(self):

        sent = self.statistics["messages_sent"]
        delivered = self.statistics["messages_delivered"]

        if sent > 0:
            delivery_rate = delivered / sent * 100
        else:
            delivery_rate = 0.0

        if delivered > 0:
            average_delay = (
                self.statistics["total_delay_ms"] / delivered
            )
        else:
            average_delay = 0.0

        return {
            **self.statistics,
            "delivery_rate_percent": delivery_rate,
            "average_delay_ms": average_delay
        }


    # ========================================================
    # 7. RESET STATISTICS
    # ========================================================

    def reset_statistics(self):

        for key in self.statistics:
            self.statistics[key] = 0


# ============================================================
# 8. INDEPENDENT TEST
# ============================================================

async def main():

    parser = argparse.ArgumentParser(description="FLISR communication demo")
    parser.add_argument(
        "--iec104", action="store_true",
        help="run an IEC-104 server and publish power-system measurements"
    )
    parser.add_argument("--ip", default="127.0.0.1", help="IEC-104 listen IP")
    parser.add_argument("--port", type=int, default=2404, help="IEC-104 TCP port")
    args = parser.parse_args()

    if args.iec104:
        from PowerSystemRepresentation import get_measurements

        telemetry = IEC104TelemetryServer(ip=args.ip, port=args.port)
        telemetry.start()
        print(f"IEC-104 server listening on {args.ip}:{args.port}; Ctrl+C to stop")
        try:
            while True:
                sent_ioas = telemetry.publish(get_measurements())
                if sent_ioas:
                    print(f"Published IOAs: {sent_ioas}")
                await asyncio.sleep(1.0)
        finally:
            telemetry.stop()
        return

    # Create RTU-to-aFLISR communication channel
    rtu_to_aflirs = CommunicationChannel(
        latency_ms=50,
        jitter_ms=10,
        packet_loss=0.05,
        random_seed=42
    )

    # Example measurement message
    measurement_message = {
        "type": "MEASUREMENT",
        "source": "RTU",
        "destination": "aFLISR",
        "voltage_kv": 19.8,
        "current_ka": 0.12
    }

    print("\n=== COMMUNICATION TEST ===")

    for i in range(10):

        received_message = await rtu_to_aflirs.transmit(
            measurement_message
        )

        if received_message is None:
            print(f"Message {i + 1}: NOT DELIVERED")

        else:
            print(f"Message {i + 1}: DELIVERED")


    # Display communication statistics
    print("\n=== COMMUNICATION STATISTICS ===")

    for key, value in rtu_to_aflirs.get_statistics().items():
        print(f"{key}: {value}")


if __name__ == "__main__":

    asyncio.run(main())
