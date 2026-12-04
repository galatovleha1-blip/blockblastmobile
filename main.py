import base64
import io
import json
import math
import os
import random
import struct
import wave
import flet as ft

try:
    import flet_audio as fta
except Exception:
    fta = None

GRID_SIZE = 8
LEVELS = [
    {"level": 1, "name": "Старт", "target": 250, "moves": 14, "preset": []},
    {"level": 2, "name": "Углы", "target": 350, "moves": 15, "preset": [(0, 0), (0, 7), (7, 0), (7, 7)]},
    {"level": 3, "name": "Ядро", "target": 450, "moves": 15, "preset": [(3, 3), (3, 4), (4, 3), (4, 4)]},
    {"level": 4, "name": "Две линии", "target": 550, "moves": 16, "preset": [(1, 2), (1, 3), (1, 4), (6, 3), (6, 4), (6, 5)]},
    {"level": 5, "name": "Крест", "target": 650, "moves": 16, "preset": [(2, 3), (3, 2), (3, 3), (3, 4), (4, 3), (5, 3)]},
    {"level": 6, "name": "Берега", "target": 750, "moves": 17, "preset": [(1, 1), (2, 1), (3, 1), (4, 6), (5, 6), (6, 6)]},
    {"level": 7, "name": "Лестница", "target": 850, "moves": 17, "preset": [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6)]},
    {"level": 8, "name": "Окно", "target": 950, "moves": 18, "preset": [(1, 1), (1, 2), (1, 5), (1, 6), (6, 1), (6, 2), (6, 5), (6, 6)]},
    {"level": 9, "name": "Архипелаг", "target": 1100, "moves": 18, "preset": [(0, 3), (0, 4), (3, 0), (4, 0), (3, 7), (4, 7), (7, 3), (7, 4)]},
    {"level": 10, "name": "Рубеж 10", "target": 1250, "moves": 19, "preset": [(2, 2), (2, 5), (3, 3), (3, 4), (4, 3), (4, 4), (5, 2), (5, 5)]},
    {"level": 11, "name": "Змейка", "target": 1400, "moves": 19, "preset": [(1, 0), (1, 1), (2, 2), (2, 3), (3, 4), (3, 5), (4, 6), (4, 7)]},
    {"level": 12, "name": "Коридоры", "target": 1550, "moves": 20, "preset": [(0, 2), (1, 2), (2, 2), (5, 5), (6, 5), (7, 5)]},
    {"level": 13, "name": "Ромб", "target": 1700, "moves": 20, "preset": [(1, 3), (2, 2), (2, 4), (3, 1), (3, 5), (4, 1), (4, 5), (5, 2), (5, 4), (6, 3)]},
    {"level": 14, "name": "Бастион", "target": 1850, "moves": 21, "preset": [(2, 1), (2, 2), (2, 3), (5, 4), (5, 5), (5, 6), (3, 6), (4, 1)]},
    {"level": 15, "name": "Сетка", "target": 2000, "moves": 21, "preset": [(1, 1), (1, 4), (1, 6), (4, 1), (4, 3), (4, 6), (6, 1), (6, 4), (6, 6)]},
    {"level": 16, "name": "Повороты", "target": 2200, "moves": 22, "preset": [(0, 1), (1, 1), (2, 1), (2, 2), (5, 5), (5, 6), (6, 6), (7, 6)]},
    {"level": 17, "name": "Крылья", "target": 2400, "moves": 22, "preset": [(2, 0), (3, 0), (3, 1), (2, 7), (3, 7), (3, 6), (5, 2), (5, 5)]},
    {"level": 18, "name": "Плотность", "target": 2650, "moves": 23, "preset": [(1, 2), (1, 3), (2, 5), (3, 1), (4, 6), (5, 2), (6, 4), (6, 5)]},
    {"level": 19, "name": "Финишная прямая", "target": 2900, "moves": 24, "preset": [(1, 1), (1, 6), (2, 3), (2, 4), (3, 2), (3, 5), (4, 2), (4, 5), (5, 3), (5, 4), (6, 1), (6, 6)]},
    {"level": 20, "name": "Финал", "target": 3200, "moves": 25, "preset": [(0, 0), (0, 7), (2, 2), (2, 3), (2, 4), (2, 5), (5, 2), (5, 3), (5, 4), (5, 5), (7, 0), (7, 7)]},
]

SHAPES = [
    [(0, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (1, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3)],
    [(0, 0), (1, 0), (2, 0), (3, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
    [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
    [(0, 0), (0, 1), (1, 0), (1, 1)],
    [(r, c) for r in range(3) for c in range(3)],
    [(0, 0), (1, 0), (1, 1)],
    [(0, 1), (1, 0), (1, 1)],
    [(0, 0), (0, 1), (1, 0)],
    [(0, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 1), (1, 1), (2, 1), (2, 0)],
    [(0, 0), (0, 1), (0, 2), (1, 0)],
    [(0, 0), (0, 1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
    [(0, 2), (1, 2), (2, 0), (2, 1), (2, 2)],
    [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)],
    [(0, 1), (1, 0), (1, 1), (1, 2)],
    [(0, 0), (0, 1), (0, 2), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
    [(0, 1), (1, 1), (2, 1), (1, 0)],
    [(0, 0), (0, 1), (1, 1), (1, 2)],
    [(0, 1), (0, 2), (1, 0), (1, 1)],
]

COLORS = [
    "#FF5964",
    "#FFA630",
    "#FFD63A",
    "#38D982",
    "#36B9FF",
    "#767CFF",
    "#CC66FF",
]


def _make_border(width: int, color: str):
    if hasattr(ft, "Border") and hasattr(ft.Border, "all"):
        return ft.Border.all(width, color)
    if hasattr(ft, "border") and hasattr(ft.border, "all"):
        return ft.border.all(width, color)
    return None


def _resolve_save_file():
    env_candidates = [
        os.getenv("FLET_APP_STORAGE_DATA"),
        os.getenv("FLET_APP_STORAGE_TEMP"),
        os.getenv("TMPDIR"),
        os.getenv("TEMP"),
        os.getenv("TMP"),
    ]
    for base in env_candidates:
        if not base or base.strip() in ("", "/"):
            continue
        folder = os.path.join(base, "BlockBlastMobile")
        try:
            os.makedirs(folder, exist_ok=True)
            probe = os.path.join(folder, ".probe")
            with open(probe, "w", encoding="utf-8") as pf:
                pf.write("1")
            os.remove(probe)
            return os.path.join(folder, "save_data.json")
        except Exception:
            continue
    return None


SAVE_FILE = _resolve_save_file()
_MEMORY_SAVE = {"best": 0, "unlocked_level": 1, "sfx_vol": 0.8}


def _build_wav_b64(notes_hz, step_sec, amp=0.6, rate=22050):
    frames = bytearray()
    for freq in notes_hz:
        n = max(1, int(rate * step_sec))
        for i in range(n):
            t = i / rate
            env = math.sin(math.pi * min(1.0, i / max(1, n * 0.15))) * (1.0 - i / n)
            sample = math.sin(2.0 * math.pi * freq * t) * env * amp
            val = max(-32767, min(32767, int(sample * 32767)))
            frames.extend(struct.pack("<h", val))
    out = io.BytesIO()
    with wave.open(out, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(bytes(frames))
    return base64.b64encode(out.getvalue()).decode("ascii")


SFX_B64 = {
    "click": _build_wav_b64([740, 988], 0.032, amp=0.6),
    "pick": _build_wav_b64([440, 587], 0.035, amp=0.55),
    "place": _build_wav_b64([262, 392], 0.055, amp=0.65),
    "clear": _build_wav_b64([523, 659, 784, 1046], 0.07, amp=0.7),
    "combo": _build_wav_b64([587, 784, 988, 1175], 0.075, amp=0.75),
    "win": _build_wav_b64([523, 659, 784, 1046, 1318], 0.085, amp=0.75),
    "gameover": _build_wav_b64([392, 330, 262], 0.13, amp=0.7),
}


def load_save():
    data = dict(_MEMORY_SAVE)
    if SAVE_FILE:
        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        data.update(loaded)
        except Exception:
            pass

    data["best"] = max(0, int(data.get("best", 0)))
    data["unlocked_level"] = min(len(LEVELS), max(1, int(data.get("unlocked_level", 1))))
    data["sfx_vol"] = max(0.0, min(1.0, float(data.get("sfx_vol", 0.8))))
    _MEMORY_SAVE.update(data)
    return data


def save_game(data):
    _MEMORY_SAVE.update(data)
    if not SAVE_FILE:
        return
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def main(page: ft.Page):
    page.title = "Block Blast"
    page.bgcolor = "#161B2E"
    page.padding = 10
    page.scroll = ft.ScrollMode.AUTO

    state = load_save()
    audio_players = {}

    if fta is not None and hasattr(page, "services"):
        for name, b64_data in SFX_B64.items():
            try:
                player = fta.Audio(
                    src=f"data:audio/wav;base64,{b64_data}",
                    autoplay=False,
                    volume=state["sfx_vol"],
                )
                page.services.append(player)
                audio_players[name] = player
            except Exception:
                pass

    def play_sfx(name: str):
        if state["sfx_vol"] <= 0.01:
            return
        player = audio_players.get(name)
        if player is not None:
            try:
                player.volume = state["sfx_vol"]
                player.play()
            except Exception:
                pass

    grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    tray = []
    selected_idx = 0
    score = 0
    combo = 0
    game_mode = "classic"
    level_idx = 0
    moves_used = 0
    round_ended = False

    score_text = ft.Text("0", size=32, weight=ft.FontWeight.BOLD, color="#FFFFFF")
    best_text = ft.Text(f"Рекорд: {state['best']}", size=15, weight=ft.FontWeight.BOLD, color="#FFD040")
    info_text = ft.Text("", size=13, color="#919EC0")
    status_text = ft.Text("", size=15, weight=ft.FontWeight.BOLD, color="#38D982")
    restart_btn = ft.Button("ИГРАТЬ ЗАНОВО", visible=False)

    board_grid = ft.Column(spacing=3, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    tray_row = ft.Row(spacing=12, alignment=ft.MainAxisAlignment.CENTER)
    levels_column = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, height=400)

    def can_place(shape, base_r, base_c):
        for dr, dc in shape:
            r, c = base_r + dr, base_c + dc
            if r < 0 or r >= GRID_SIZE or c < 0 or c >= GRID_SIZE:
                return False
            if grid[r][c] is not None:
                return False
        return True

    def clear_lines():
        nonlocal score, combo
        full_rows = [r for r in range(GRID_SIZE) if all(grid[r][c] is not None for c in range(GRID_SIZE))]
        full_cols = [c for c in range(GRID_SIZE) if all(grid[r][c] is not None for r in range(GRID_SIZE))]
        lines = len(full_rows) + len(full_cols)
        if lines == 0:
            combo = 0
            return
        combo += 1
        play_sfx("combo" if (combo > 1 or lines > 1) else "clear")
        for r in full_rows:
            for c in range(GRID_SIZE):
                grid[r][c] = None
        for c in full_cols:
            for r in range(GRID_SIZE):
                grid[r][c] = None
        gained = lines * 100 * lines * combo
        score += gained
        status_text.value = f"+{gained}" + (f" COMBO x{combo}!" if combo > 1 else "")

    def has_any_move():
        for item in tray:
            if item is None:
                continue
            for r in range(GRID_SIZE):
                for c in range(GRID_SIZE):
                    if can_place(item["shape"], r, c):
                        return True
        return False

    def spawn_tray():
        nonlocal tray, selected_idx
        tray = [
            {"shape": random.choice(SHAPES), "color": random.choice(COLORS)}
            for _ in range(3)
        ]
        selected_idx = next((i for i, item in enumerate(tray) if item is not None), 0)

    def render_board():
        rows = []
        for r in range(GRID_SIZE):
            row_cells = []
            for c in range(GRID_SIZE):
                col = grid[r][c]
                cell = ft.Container(
                    width=34,
                    height=34,
                    bgcolor=col if col else "#2D3758",
                    border_radius=6,
                    on_click=lambda e, rr=r, cc=c: on_cell_click(rr, cc),
                )
                row_cells.append(cell)
            rows.append(ft.Row(row_cells, spacing=3, alignment=ft.MainAxisAlignment.CENTER))
        board_grid.controls = rows

    def render_tray():
        slots = []
        for idx, item in enumerate(tray):
            if item is None:
                slots.append(ft.Container(width=80, height=80))
                continue
            shape = item["shape"]
            color = item["color"]
            max_r = max(r for r, _ in shape) + 1
            max_c = max(c for _, c in shape) + 1
            shape_set = set(shape)
            mini_rows = []
            for r in range(max_r):
                mini_cells = []
                for c in range(max_c):
                    filled = (r, c) in shape_set
                    mini_cells.append(
                        ft.Container(
                            width=13,
                            height=13,
                            bgcolor=color if filled else "transparent",
                            border_radius=3,
                        )
                    )
                mini_rows.append(ft.Row(mini_cells, spacing=2))
            is_sel = idx == selected_idx
            slots.append(
                ft.Container(
                    content=ft.Column(mini_rows, spacing=2, tight=True),
                    padding=7,
                    bgcolor="#202842",
                    border=_make_border(2, "#48C3FF" if is_sel else "#2D3758"),
                    border_radius=10,
                    on_click=lambda e, i=idx: select_piece(i),
                )
            )
        tray_row.controls = slots

    def refresh_ui():
        if game_mode == "level":
            cfg = LEVELS[level_idx]
            rem = max(0, cfg["moves"] - moves_used)
            score_text.value = f"{score}/{cfg['target']}"
            info_text.value = f"Уровень {cfg['level']} • Ходов осталось: {rem}"
        else:
            score_text.value = str(score)
            info_text.value = "Классический режим"
        best_text.value = f"Рекорд: {state['best']}"
        restart_btn.visible = round_ended
        render_board()
        render_tray()
        page.update()

    def select_piece(idx: int):
        nonlocal selected_idx
        if round_ended or idx < 0 or idx >= len(tray) or tray[idx] is None:
            return
        selected_idx = idx
        play_sfx("pick")
        render_tray()
        page.update()

    def on_cell_click(r: int, c: int):
        nonlocal score, moves_used, round_ended, selected_idx
        if round_ended or selected_idx is None or selected_idx >= len(tray) or tray[selected_idx] is None:
            return
        piece = tray[selected_idx]
        if not can_place(piece["shape"], r, c):
            return

        for dr, dc in piece["shape"]:
            grid[r + dr][c + dc] = piece["color"]

        play_sfx("place")
        score += len(piece["shape"]) * 10
        moves_used += 1
        tray[selected_idx] = None
        status_text.value = ""
        clear_lines()

        if score > state["best"]:
            state["best"] = score
            save_game(state)

        if game_mode == "level":
            cfg = LEVELS[level_idx]
            if score >= cfg["target"]:
                play_sfx("win")
                if cfg["level"] >= state["unlocked_level"] and cfg["level"] < len(LEVELS):
                    state["unlocked_level"] = cfg["level"] + 1
                    save_game(state)
                status_text.value = f"Уровень {cfg['level']} пройден!"
                round_ended = True
                refresh_ui()
                return
            if moves_used >= cfg["moves"]:
                play_sfx("gameover")
                status_text.value = "Ходы закончились!"
                round_ended = True
                refresh_ui()
                return

        if all(x is None for x in tray):
            spawn_tray()
        else:
            selected_idx = next((i for i, item in enumerate(tray) if item is not None), 0)

        if not has_any_move():
            play_sfx("gameover")
            status_text.value = "Нет доступных ходов!"
            round_ended = True

        refresh_ui()

    def start_game(mode: str, lvl: int = 0):
        nonlocal grid, score, combo, game_mode, level_idx, moves_used, round_ended
        play_sfx("click")
        game_mode = mode
        level_idx = lvl
        score = 0
        combo = 0
        moves_used = 0
        round_ended = False
        status_text.value = ""
        grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        if mode == "level":
            cfg = LEVELS[level_idx]
            for idx_cell, (pr, pc) in enumerate(cfg["preset"]):
                grid[pr][pc] = COLORS[idx_cell % len(COLORS)]
        spawn_tray()
        show_game()

    restart_btn.on_click = lambda e: start_game(game_mode, level_idx)

    def on_volume_change(e):
        state["sfx_vol"] = float(e.control.value)
        save_game(state)
        play_sfx("click")

    def build_levels_list():
        items = []
        for idx, cfg in enumerate(LEVELS):
            open_lvl = cfg["level"] <= state["unlocked_level"]
            items.append(
                ft.Button(
                    f"Ур.{cfg['level']} {cfg['name']} — {cfg['target']} очков ({cfg['moves']} х.)",
                    disabled=not open_lvl,
                    on_click=lambda e, i=idx: start_game("level", i),
                )
            )
        levels_column.controls = items

    def show_menu():
        play_sfx("click")
        page.controls.clear()
        page.controls.append(
            ft.Column(
                [
                    ft.Container(height=32),
                    ft.Text("BLOCK BLAST", size=38, weight=ft.FontWeight.BOLD, color="#48C3FF"),
                    ft.Text(f"Рекорд: {state['best']}", size=20, weight=ft.FontWeight.BOLD, color="#FFD040"),
                    ft.Container(height=14),
                    ft.Button("ИГРАТЬ", width=220, height=48, on_click=lambda e: start_game("classic")),
                    ft.Button("УРОВНИ (1-20)", width=220, height=48, on_click=lambda e: show_levels()),
                    ft.Button("НАСТРОЙКИ", width=220, height=48, on_click=lambda e: show_settings()),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            )
        )
        page.update()

    def show_levels():
        play_sfx("click")
        build_levels_list()
        page.controls.clear()
        page.controls.append(
            ft.Column(
                [
                    ft.Text("УРОВНИ (1-20)", size=28, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    levels_column,
                    ft.Button("НАЗАД", width=200, height=46, on_click=lambda e: show_menu()),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            )
        )
        page.update()

    def show_settings():
        play_sfx("click")
        slider = ft.Slider(
            min=0.0,
            max=1.0,
            divisions=20,
            value=state["sfx_vol"],
            label="{value}",
            on_change=on_volume_change,
        )
        page.controls.clear()
        page.controls.append(
            ft.Column(
                [
                    ft.Container(height=36),
                    ft.Text("НАСТРОЙКИ", size=28, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    ft.Text("Громкость звуков", size=16, color="#919EC0"),
                    slider,
                    ft.Button("НАЗАД", width=200, height=46, on_click=lambda e: show_menu()),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
            )
        )
        page.update()

    def show_game():
        page.controls.clear()
        top_bar = ft.Row(
            [
                ft.Button("МЕНЮ", on_click=lambda e: show_menu()),
                best_text,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        page.controls.append(
            ft.Column(
                [
                    top_bar,
                    info_text,
                    score_text,
                    status_text,
                    restart_btn,
                    ft.Container(
                        content=board_grid,
                        padding=8,
                        bgcolor="#202842",
                        border_radius=14,
                    ),
                    ft.Container(height=6),
                    tray_row,
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
            )
        )
        refresh_ui()

    show_menu()


if __name__ == "__main__":
    ft.run(main)
