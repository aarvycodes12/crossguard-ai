
import plotly.graph_objects as go


def render_railway_scene(sim):

    fig = go.Figure()

    # ---------------- ROAD ----------------

    fig.add_shape(
        type="rect",
        x0=44, x1=56,
        y0=-25, y1=25,
        fillcolor="#454545",
        line=dict(width=0),
        layer="below"
    )

    # Road lane markings
    for y in range(-24, 25, 5):
        fig.add_shape(
            type="line",
            x0=49.8, x1=50.2,
            y0=y, y1=y + 2,
            line=dict(color="white", width=2, dash="dash")
        )

    # ---------------- RAILWAY TRACK ----------------

    fig.add_shape(
        type="rect",
        x0=0, x1=100,
        y0=-3, y1=3,
        fillcolor="#333333",
        line=dict(width=0),
        layer="below"
    )

    # Rails
    for y in [-2, 2]:
        fig.add_shape(
            type="line",
            x0=0, x1=100,
            y0=y, y1=y,
            line=dict(color="#D1D5DB", width=4)
        )

    # Sleepers
    for x in range(0, 101, 4):
        fig.add_shape(
            type="line",
            x0=x, x1=x,
            y0=-3, y1=3,
            line=dict(color="#A07850", width=2)
        )

    # ---------------- BUFFER ZONE ----------------

    fig.add_shape(
        type="rect",
        x0=44, x1=56,
        y0=-8, y1=8,
        fillcolor="rgba(34,197,94,0.15)",
        line=dict(color="#22C55E", width=2, dash="dash"),
        layer="below"
    )

    fig.add_annotation(
        x=62, y=0,
        text="RAILWAY DANGER ZONE",
        showarrow=False,
        xanchor="left",
        font=dict(color="#FCA5A5", size=10)
    )

    fig.add_annotation(
        x=50, y=10,
        text="UPPER BUFFER AREA",
        showarrow=False,
        font=dict(color="#86EFAC", size=10)
    )

    fig.add_annotation(
        x=50, y=-10,
        text="LOWER BUFFER AREA",
        showarrow=False,
        font=dict(color="#86EFAC", size=10)
    )

    # ---------------- FOUR GATES ----------------

    gates = [
        ("UPPER OUTER", 19, sim.left_outer_closed, "left"),
        ("UPPER MAIN", 9, sim.left_main_closed, "left"),
        ("LOWER MAIN", -9, sim.right_main_closed, "right"),
        ("LOWER OUTER", -19, sim.right_outer_closed, "right")
    ]

    for name, y, closed, side in gates:

        if closed:
            # Barrier extends across the road
            x0, x1 = 44, 56
            y0, y1 = y, y
            gate_color = "#EF4444"
        else:
            # Raised barrier
            x0, x1 = 50, 55
            y0, y1 = y, y + (5 if y > 0 else -5)
            gate_color = "#22C55E"

        fig.add_shape(
            type="line",
            x0=x0, x1=x1,
            y0=y0, y1=y1,
            line=dict(color=gate_color, width=7)
        )

        label_x = 38 if side == "left" else 62

        fig.add_annotation(
            x=label_x,
            y=y,
            text=f"{name}: {'CLOSED' if closed else 'OPEN'}",
            showarrow=False,
            xanchor="right" if side == "left" else "left",
            font=dict(color=gate_color, size=9)
        )

    # ---------------- TRAIN ----------------

    train_x = 50 + (sim.train_distance / 1000) * 40

    if sim.train_started and not sim.train_passed:

        # Locomotive
        fig.add_shape(
            type="rect",
            x0=train_x - 5,
            x1=train_x + 3,
            y0=-1.5,
            y1=1.5,
            fillcolor="#F59E0B",
            line=dict(color="white", width=1)
        )

        # Locomotive front
        fig.add_shape(
            type="rect",
            x0=train_x + 1,
            x1=train_x + 3,
            y0=-1,
            y1=1,
            fillcolor="#FDE68A",
            line=dict(width=0)
        )

        # Coaches
        for i in range(1, 5):

            coach_x = train_x - 5 - (i * 9)

            fig.add_shape(
                type="rect",
                x0=coach_x - 8,
                x1=coach_x,
                y0=-1.3,
                y1=1.3,
                fillcolor="#2563EB",
                line=dict(color="white", width=1)
            )

        fig.add_annotation(
            x=train_x,
            y=5,
            text="TRAIN",
            showarrow=False,
            font=dict(color="#FBBF24", size=13)
        )

    elif sim.train_passed:

        fig.add_annotation(
            x=50,
            y=5,
            text="TRAIN PASSED",
            showarrow=False,
            font=dict(color="#22C55E", size=13)
        )

    # ---------------- VEHICLE / OBSTACLE ----------------

    vehicle_visible = (
        sim.track_occupied
        or sim.buffer_occupied
        or sim.vehicle_visible
    )

    if vehicle_visible:

        vehicle_y = -12 if sim.buffer_occupied else 0

        # Car body
        fig.add_shape(
            type="rect",
            x0=46.5, x1=53.5,
            y0=vehicle_y - 1.7,
            y1=vehicle_y + 1.7,
            fillcolor="#A855F7",
            line=dict(color="white", width=2)
        )

        # Car windows
        fig.add_shape(
            type="rect",
            x0=48, x1=52,
            y0=vehicle_y - 1,
            y1=vehicle_y + 1,
            fillcolor="#CBD5E1",
            line=dict(width=1)
        )

        fig.add_annotation(
            x=50,
            y=vehicle_y,
            text="CAR",
            showarrow=False,
            font=dict(color="#111827", size=10)
        )

    # ---------------- WARNING SYSTEM ----------------

    if sim.warning_lights:
        warning_text = "WARNING LIGHTS + BUZZER ACTIVE"
        warning_color = "#FBBF24"
    else:
        warning_text = "WARNING SYSTEM STANDBY"
        warning_color = "#94A3B8"

    fig.add_annotation(
        x=50,
        y=24,
        text=warning_text,
        showarrow=False,
        font=dict(color=warning_color, size=12)
    )

    # ---------------- TRAIN MOVEMENT STATUS ----------------

    movement_text = (
        "TRAIN MOVING"
        if sim.train_moving
        else "TRAIN STOPPED"
    )

    fig.add_annotation(
        x=5,
        y=24,
        text=movement_text,
        showarrow=False,
        xanchor="left",
        font=dict(
            color="#22C55E" if sim.train_moving else "#EF4444",
            size=11
        )
    )

    # ---------------- LAYOUT ----------------

    fig.update_layout(
        title="CROSSGUARD AI - LIVE RAILWAY CROSSING",
        height=650,
        template="plotly_dark",
        showlegend=False,
        margin=dict(l=110, r=110, t=65, b=20),
        xaxis=dict(
            range=[0, 100],
            visible=False
        ),
        yaxis=dict(
            range=[-27, 27],
            visible=False,
            scaleanchor="x",
            scaleratio=1
        )
    )

    return fig
