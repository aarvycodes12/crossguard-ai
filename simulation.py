import time


class CrossingSimulation:
    """Academic digital-twin simulation; not real railway signalling logic."""

    def __init__(self):
        self.reset()

    def reset(self):
        # Train movement (distance is the train front's distance from the crossing)
        self.train_started = False
        self.train_distance = 1000.0
        self.train_speed = 220.0
        self.train_length_m = 200.0
        self.crossing_length_m = 175.0
        self.train_passed = False
        self.train_moving = False

        # Automatic sequence
        self.auto_mode = False
        self.phase = "IDLE"
        self.resume_phase = "APPROACHING"
        self._vehicle_recovery = False
        self.last_tick = time.monotonic()
        self.phase_started = time.monotonic()

        # Outer gates close before train movement; inner gates close after
        # the simulated entry/exit axle counts match.
        self.left_outer_closed = False
        self.right_outer_closed = False
        self.left_main_closed = False
        self.right_main_closed = False
        self.left_buffer_closed = False
        self.right_buffer_closed = False

        # Vehicle and buffer zone
        self.vehicle_visible = False
        self.vehicle_position = 49.0
        self.vehicle_target_x = 35.0
        self.vehicle_speed = 13.0
        self.buffer_occupied = False
        self.track_occupied = False
        self.obstacle_detected = False

        # Sensors / safety inputs
        self.camera_working = True
        self.camera_feed_fresh = True
        self.camera_detection_confident = True
        self.ultrasonic_working = True
        self.distance_cm = 100
        self.network_connected = True
        self.visibility = "Clear"
        self.power_available = True

        # Simulated wheel/axle counters. Nine detection points span the
        # simulated train length; exit detections are delayed by crossing length.
        self.axles_in = 0
        self.axles_out = 0
        self.axle_points = 9
        self.axle_spacing_m = self.train_length_m / (self.axle_points - 1)
        self._in_seen = set()
        self._out_seen = set()
        self._last_train_distance = self.train_distance

        self.warning_lights = False
        self.buzzer = False
        self.events = ["Simulation initialized"]

    def log_event(self, message):
        self.events.insert(0, message)
        self.events = self.events[:50]

    def camera_clear(self):
        return (
            self.camera_working
            and self.camera_feed_fresh
            and self.camera_detection_confident
            and not self.obstacle_detected
            and not self.track_occupied
        )

    def sensor_health(self):
        return (
            self.camera_working
            and self.camera_feed_fresh
            and self.ultrasonic_working
            and self.power_available
        )

    def safety_conditions_ok(self):
        return (
            self.camera_clear()
            and self.sensor_health()
            and self.network_connected
            and self.visibility == "Clear"
            and self.power_available
        )

    def outer_and_buffer_gates_closed(self):
        return all((
            self.left_outer_closed,
            self.right_outer_closed,
            self.left_buffer_closed,
            self.right_buffer_closed,
        ))

    def gates_closed(self):
        return all((
            self.left_outer_closed,
            self.right_outer_closed,
            self.left_buffer_closed,
            self.right_buffer_closed,
            self.left_main_closed,
            self.right_main_closed,
        ))

    def axle_count_verified(self):
        return self.axles_in == self.axles_out and self.axles_in > 0

    def movement_permitted(self):
        # Main/inner gates intentionally remain open until the wheel counts
        # match after the train has passed the monitored section.
        return self.safety_conditions_ok() and self.outer_and_buffer_gates_closed()

    def start_auto(self):
        if self.auto_mode:
            return
        if self.phase in ("COMPLETE", "STOPPED"):
            self.reset()

        self.auto_mode = True
        self.train_started = True
        self.train_passed = False
        self.phase = "APPROACHING"
        self.resume_phase = "APPROACHING"
        self._vehicle_recovery = False
        self.last_tick = time.monotonic()
        self.phase_started = self.last_tick
        self.log_event(f"Train approaching at {self.train_speed:.0f} km/h")

    def stop_auto(self):
        self.auto_mode = False
        self.train_moving = False
        self.phase = "STOPPED"
        self.log_event("Simulation stopped")

    def set_obstacle(self, detected):
        detected = bool(detected)
        if detected and not self.obstacle_detected and not self.buffer_occupied:
            self.obstacle_detected = True
            self.track_occupied = True
            self.vehicle_visible = True
            self.vehicle_position = 49.0
            self.log_event("Camera detected a vehicle in the crossing approach")
            if self.auto_mode and self.phase not in ("VEHICLE_TO_BUFFER", "CLOSING_BUFFER"):
                self.resume_phase = self.phase
                self._vehicle_recovery = True
                self.phase = "VEHICLE_TO_BUFFER"
                self.train_moving = False
                self.phase_started = time.monotonic()
        elif not detected and self.obstacle_detected:
            # A manual toggle-off represents removal only if the vehicle has
            # not already been moved into the protected buffer area.
            self.obstacle_detected = False
            self.track_occupied = False
            self.vehicle_visible = False
            self.log_event("Vehicle obstacle manually cleared")

    def record_axle_in(self):
        self.axles_in += 1
        self.log_event(f"Wheel counter A: {self.axles_in}")

    def record_axle_out(self):
        self.axles_out += 1
        self.log_event(f"Wheel counter B: {self.axles_out}")

    def _update_axle_counters(self, previous_distance, current_distance):
        # Entry counter A records each simulated axle as it reaches the crossing.
        # Exit counter B records the same axle only after crossing_length_m more
        # travel. This makes equality occur at the complete-clearance point.
        for index in range(self.axle_points):
            axle_offset = index * self.axle_spacing_m
            entry_threshold = -axle_offset
            exit_threshold = -(self.crossing_length_m + axle_offset)

            if index not in self._in_seen and previous_distance > entry_threshold >= current_distance:
                self._in_seen.add(index)
                self.record_axle_in()

            if index not in self._out_seen and previous_distance > exit_threshold >= current_distance:
                self._out_seen.add(index)
                self.record_axle_out()

    def tick(self):
        now = time.monotonic()
        dt = max(0.0, min(now - self.last_tick, 0.10))
        self.last_tick = now

        if not self.auto_mode:
            return

        # If a vehicle is detected, stop the train and move the vehicle
        # out of the track into the buffer zone before allowing train movement.
        if self.obstacle_detected and self.phase != "VEHICLE_TO_BUFFER":
            self.resume_phase = self.phase
            self.phase = "VEHICLE_TO_BUFFER"
            self.train_moving = False
            self.log_event("Train stopped: obstacle detected")

        if self.phase == "VEHICLE_TO_BUFFER":
            self.train_moving = False
            step = self.vehicle_speed * dt
            if self.vehicle_position > self.vehicle_target_x:
                self.vehicle_position = max(self.vehicle_target_x, self.vehicle_position - step)

            if self.vehicle_position <= self.vehicle_target_x:
                self.vehicle_position = self.vehicle_target_x
                self.track_occupied = False
                self.obstacle_detected = False
                self.buffer_occupied = True
                self.phase = "CLOSING_BUFFER"
                self.phase_started = now
                self.log_event("Vehicle moved into buffer zone; closing buffer gates")
            return

        if self.phase == "CLOSING_BUFFER":
            self.train_moving = False
            if now - self.phase_started >= 0.85:
                self.left_buffer_closed = True
                self.right_buffer_closed = True
                if self._vehicle_recovery:
                    self.phase = self.resume_phase
                    self._vehicle_recovery = False
                else:
                    self.phase = "READY"
                self.phase_started = now
                self.log_event("Both buffer gates CLOSED; track is clear")
            return

        # Fail-safe: any safety fault holds the train.
        if not self.safety_conditions_ok():
            if self.phase != "HOLD":
                self.resume_phase = self.phase
                self.log_event("Train held: safety condition failed")
            self.train_moving = False
            self.phase = "HOLD"
            return

        if self.phase == "HOLD":
            self.train_moving = False
            self.phase = self.resume_phase
            self.phase_started = now
            self.log_event("Safety conditions restored")
            return

        if self.phase == "APPROACHING":
            self.train_moving = True
            previous = self.train_distance
            self.train_distance -= (self.train_speed * 1000 / 3600) * dt
            self._last_train_distance = self.train_distance

            if self.train_distance <= 800:
                self.train_moving = False
                self.warning_lights = True
                self.buzzer = True
                self.phase = "CLOSING_OUTER"
                self.phase_started = now
                self.log_event("Train approach warning activated; closing outer gates")

        elif self.phase == "CLOSING_OUTER":
            self.train_moving = False
            if now - self.phase_started >= 0.85:
                self.left_outer_closed = True
                self.right_outer_closed = True
                self.phase = "CLOSING_BUFFER"
                self.phase_started = now
                self.log_event("Both outer gates CLOSED; securing buffer gates")

        elif self.phase == "READY":
            self.train_moving = False
            if self.outer_and_buffer_gates_closed() and self.safety_conditions_ok():
                self.phase = "MOVING"
                self.log_event("Track clear and buffer secured; train proceeding")

        elif self.phase == "MOVING":
            if not self.movement_permitted():
                self.train_moving = False
                self.resume_phase = "MOVING"
                self.phase = "HOLD"
                self.log_event("Train held by safety controller")
                return

            self.train_moving = True
            previous = self.train_distance
            self.train_distance -= (self.train_speed * 1000 / 3600) * dt
            self._update_axle_counters(previous, self.train_distance)

            rear_clear_distance = self.train_length_m + self.crossing_length_m
            if self.axle_count_verified() and self.train_distance <= -rear_clear_distance:
                self.train_moving = False
                self.train_passed = True
                self.left_main_closed = True
                self.right_main_closed = True
                self.warning_lights = False
                self.buzzer = False
                self.phase = "COMPLETE"
                self.auto_mode = False
                self.log_event("Wheel counts match (A = B); train rear cleared; inner gates CLOSED")
                self.log_event("All gates remain CLOSED until manual reset")

        elif self.phase == "COMPLETE":
            self.train_moving = False

    def reset_simulation(self):
        self.reset()
