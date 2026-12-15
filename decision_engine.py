
def decide_signal(
    track_occupied=False,
    camera_working=True,
    ultrasonic_working=True,
    network_status="Connected",
    visibility="Clear",
    power_available=True,
    gates_closed=True
):
    """
    Simulated railway crossing signal decision engine.
    This is a prototype indication, not real railway authority.
    """

    # 1. Power failure
    if not power_available:
        return {
            "signal": "RED",
            "message": "Power failure - operation restricted",
            "action": "Hold simulated proceed indication"
        }

    # 2. Obstacle detected
    if track_occupied:
        return {
            "signal": "RED",
            "message": "Track blocked - obstacle detected",
            "action": "Display obstacle warning and video"
        }

    # 3. Sensor failure
    if not camera_working or not ultrasonic_working:
        return {
            "signal": "RED",
            "message": "Sensor failure - track status unverified",
            "action": "Hold simulated proceed indication"
        }

    # 4. Gates must be closed before GREEN
    if not gates_closed:
        return {
            "signal": "RED",
            "message": "Gates are not fully closed",
            "action": "Complete gate closure"
        }

    # 5. No network
    if network_status == "Disconnected":
        return {
            "signal": "RED",
            "message": "Network unavailable - fail-safe mode",
            "action": "Hold simulated proceed indication"
        }

    # 6. Weak network
    if network_status == "Weak":
        return {
            "signal": "RED",
            "message": "Weak network - use refreshed photo",
            "action": "Refresh and display latest photo"
        }

    # 7. Poor visibility
    if visibility in ["Fog", "Darkness"]:
        return {
            "signal": "AMBER",
            "message": f"Reduced visibility: {visibility}",
            "action": "Display caution indication"
        }

    # 8. Normal condition
    return {
        "signal": "GREEN",
        "message": "Crossing conditions verified clear",
        "action": "Display simulated proceed indication"
    }
