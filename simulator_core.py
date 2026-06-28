import math
import random
from dataclasses import dataclass


@dataclass
class SimulationParams:
    cell_radius_km: float = 0.8
    rings: int = 2
    tx_power_dbm: float = 43.0
    noise_floor_dbm: float = -100.0
    pl0_db: float = 30.0
    path_loss_exp: float = 3.0
    min_distance_km: float = 0.05
    reuse_groups: int = 3


class CellularSimulation:
    def __init__(self, params: SimulationParams = SimulationParams()):
        self.params = params
        self.cells = []
        self.bs_positions = []
        self.bs_groups = []
        self.frequency_groups = []
        self.freq_colors = {}

        self.user_x = 0
        self.user_y = 0
        self.angle = 0

        self.serving_idx = 0
        self.handoffs = 0

        self._build_network()

    def _build_network(self):
        self.cells.clear()
        self.bs_positions.clear()
        self.bs_groups.clear()

        directions = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]

        self.cells.append((0, 0, 0, 0))

        for ring in range(1, self.params.rings + 1):
            q, r = ring, 0
            for d in range(6):
                dq, dr = directions[d]
                for _ in range(ring):
                    x = self.params.cell_radius_km * (3/2 * q)
                    y = self.params.cell_radius_km * (math.sqrt(3) * (r + q/2))
                    self.cells.append((q, r, x, y))
                    q += dq
                    r += dr

        for (q, r, x, y) in self.cells:
            self.bs_positions.append((x, y))

        groups = self.params.reuse_groups
        self.frequency_groups = [f"F{i+1}" for i in range(groups)]

        for i in range(len(self.cells)):
            self.bs_groups.append(self.frequency_groups[i % groups])

        colors = ["#ef4444", "#22c55e", "#3b82f6", "#f59e0b", "#a855f7", "#14b8a6", "#e11d48"]
        for i, g in enumerate(self.frequency_groups):
            self.freq_colors[g] = colors[i % len(colors)]

    def reset(self):
        self.user_x = 0
        self.user_y = 0
        self.angle = 0
        self.serving_idx = 0
        self.handoffs = 0

    def _path_loss(self, d):
        d = max(d, self.params.min_distance_km)
        return self.params.pl0_db + 10 * self.params.path_loss_exp * math.log10(d)

    def _dbm_to_mw(self, dbm):
        return 10 ** (dbm / 10)

    def _mw_to_dbm(self, mw):
        return 10 * math.log10(mw)

    def step(self, t, speed=1.0):
        self.angle += 0.05 * speed
        self.user_x = 1.5 * math.cos(self.angle)
        self.user_y = 1.5 * math.sin(self.angle)

        rss_list = []
        for (bx, by) in self.bs_positions:
            d = math.hypot(self.user_x - bx, self.user_y - by)
            pl = self._path_loss(d)
            rss = self.params.tx_power_dbm - pl
            rss_list.append(rss)

        best_idx = rss_list.index(max(rss_list))
        handoff_event = False

        if best_idx != self.serving_idx:
            self.handoffs += 1
            self.serving_idx = best_idx
            handoff_event = True

        serving_group = self.bs_groups[self.serving_idx]

        signal_mw = self._dbm_to_mw(rss_list[self.serving_idx])

        interference_mw = 0
        interferers = 0

        for i, rss in enumerate(rss_list):
            if i != self.serving_idx and self.bs_groups[i] == serving_group:
                interference_mw += self._dbm_to_mw(rss)
                interferers += 1

        noise_mw = self._dbm_to_mw(self.params.noise_floor_dbm)

        sinr = signal_mw / (interference_mw + noise_mw)
        sinr_db = 10 * math.log10(sinr)

        interference_dbm = self._mw_to_dbm(interference_mw) if interference_mw > 0 else -120

        bx, by = self.bs_positions[self.serving_idx]

        return {
            "time_s": t,
            "user_x": self.user_x,
            "user_y": self.user_y,
            "serving_idx": self.serving_idx,
            "serving_group": serving_group,
            "serving_rss_dbm": rss_list[self.serving_idx],
            "interference_dbm": interference_dbm,
            "sinr_db": sinr_db,
            "handoffs": self.handoffs,
            "handoff_event": handoff_event,
            "interferers": interferers,
            "serving_bx": bx,
            "serving_by": by,
        }