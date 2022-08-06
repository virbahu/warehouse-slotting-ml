import numpy as np

class WarehouseSim:
    """Warehouse operations simulation with throughput and utilization analysis."""
    def __init__(self, n_pickers=10, n_docks=6, picks_per_hour=80):
        self.n_pickers = n_pickers; self.n_docks = n_docks; self.pph = picks_per_hour

    def simulate_day(self, n_orders=500, seed=42):
        rng = np.random.default_rng(seed)
        lines_per_order = rng.poisson(4, n_orders) + 1
        total_picks = int(np.sum(lines_per_order))
        pick_hours = total_picks / self.pph
        picker_hours_avail = self.n_pickers * 8
        utilization = min(pick_hours / picker_hours_avail * 100, 100)
        throughput = total_picks / 8
        orders_per_hour = n_orders / 8
        avg_cycle = rng.exponential(15, n_orders)
        return {
            "orders": n_orders, "total_picks": total_picks,
            "picks_per_hour": round(throughput, 0), "orders_per_hour": round(orders_per_hour, 1),
            "picker_utilization": round(utilization, 1),
            "avg_cycle_time_min": round(np.mean(avg_cycle), 1),
            "p95_cycle_time_min": round(np.percentile(avg_cycle, 95), 1),
            "can_handle": pick_hours <= picker_hours_avail
        }

    def capacity_plan(self, demand_forecast, target_util=85):
        """Calculate pickers needed for target utilization."""
        total_picks = sum(d * 4 for d in demand_forecast)  # avg 4 lines/order
        pick_hours = total_picks / self.pph
        days = len(demand_forecast)
        daily_hours = pick_hours / days
        pickers_needed = int(np.ceil(daily_hours / 8 / (target_util/100)))
        return {"pickers_needed": pickers_needed, "current_pickers": self.n_pickers,
                "gap": max(0, pickers_needed - self.n_pickers)}

if __name__ == "__main__":
    wh = WarehouseSim(n_pickers=12, n_docks=8, picks_per_hour=90)
    result = wh.simulate_day(600)
    print(f"Picks/hr: {result['picks_per_hour']} | Utilization: {result['picker_utilization']}% | Can handle: {result['can_handle']}")
    plan = wh.capacity_plan([500, 600, 700, 800, 650, 550, 500])
    print(f"Pickers needed: {plan['pickers_needed']} (gap: {plan['gap']})")
