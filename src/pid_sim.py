import csv
from pathlib import Path

def simulate_cruise(
    target_speed: float = 25.0,
    kp: float = 800.0,
    ki: float = 40.0,
    kd: float = 120.0,
    dt: float = 0.1,
    duration: float = 30.0,
) -> list[dict[str, float]]:
    mass = 1200.0
    drag_coeff = 30.0
    max_force = 4500.0
    slope_force = 350.0

    speed = 0.0
    integral = 0.0
    prev_error = target_speed
    rows: list[dict[str, float]] = []

    steps = int(duration / dt)
    for step in range(steps + 1):
        t = round(step * dt, 2)
        error = target_speed - speed
        integral += error * dt
        derivative = (error - prev_error) / dt if step > 0 else 0.0

        raw_force = kp * error + ki * integral + kd * derivative
        force = max(0.0, min(max_force, raw_force))

        rows.append(
            {
                "time_s": t,
                "speed_mps": round(speed, 3),
                "target_mps": target_speed,
                "force_n": round(force, 1),
            }
        )

        acceleration = (force - drag_coeff * speed - slope_force) / mass
        speed = max(0.0, speed + acceleration * dt)
        prev_error = error

    return rows

def save_csv(rows: list[dict[str, float]], out_path: Path) -> None:
    with out_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["time_s", "speed_mps", "target_mps", "force_n"]
        )
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    results = simulate_cruise()
    output = Path("cruise_log.csv")
    save_csv(results, output)
    final_speed = results[-1]["speed_mps"]
    peak_speed = max(r["speed_mps"] for r in results)
    print(f"Saved {len(results)} rows to {output}")
    print(f"Peak speed: {peak_speed:.2f} m/s | Final speed: {final_speed:.2f} m/s")