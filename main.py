import json
import math
import os
import random
import flet as ft

GRID_SIZE = 8

THEMES = {
    "Классика": {
        "bg": "#161B2E",
        "panel": "#202842",
        "empty": "#2D3758",
        "text": "#F5F8FF",
        "muted": "#919EC0",
        "accent": "#48C3FF",
        "gold": "#FFD040",
        "blocks": ["#FF5964", "#FFA630", "#FFD63A", "#38D982", "#36B9FF", "#767CFF", "#CC66FF"],
    },
    "Неон": {
        "bg": "#0C0C14",
        "panel": "#161624",
        "empty": "#222236",
        "text": "#FFFFFF",
        "muted": "#8787AF",
        "accent": "#00FFD5",
        "gold": "#FFE600",
        "blocks": ["#FF2A85", "#00F0FF", "#39FF14", "#FFBE0B", "#B5179E", "#FF6B35", "#4CC9F0"],
    },
    "Закат": {
        "bg": "#261424",
        "panel": "#381D34",
        "empty": "#4A2744",
        "text": "#FFF2EB",
        "muted": "#C396A5",
        "accent": "#FF825C",
        "gold": "#FFD75A",
        "blocks": ["#FF5E5B", "#FF9A52", "#FFCE54", "#ED5565", "#AC92EC", "#4FC1E9", "#A0D468"],
    },
}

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

TRACKS = [
    "Утренний бриз",
    "Ночной космос",
    "Тёплый дождь",
    "Звёздная пыль",
]


def load_save(path):
    default = {
        "best": 0,
        "theme": "Классика",
        "track_idx": 0,
        "sound_on": True,
        "show_ghost": True,
    }
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                default.update(data)
        except Exception:
            pass
    return default


def write_save(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def main(page: ft.Page):
    page.title = "Block Blast Mobile"
    page.padding = 0
    page.spacing = 0
    page.theme_mode = ft.ThemeMode.DARK

    storage_dir = page.session_storage.get("app_data_dir") or os.path.join(
        os.getenv("APPDATA") or os.path.expanduser("~"), "BlockBlastMobile"
    )
    save_path = os.path.join(storage_dir, "save.json")
    data = load_save(save_path)

    state = {
        "screen": "MENU",  # MENU, GAME, SETTINGS, PAUSE
        "prev_screen": "MENU",
        "grid": [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)],
        "tray": [],  # [{"shape": ..., "color": ..., "used": False}]
        "selected_idx": None,
        "score": 0,
        "combo": 0,
        "game_over": False,
    }

    def theme():
        return THEMES.get(data["theme"], THEMES["Классика"])

    def can_place(shape, base_r, base_c):
        for dr, dc in shape:
            r, c = base_r + dr, base_c + dc
            if r < 0 or r >= GRID_SIZE or c < 0 or c >= GRID_SIZE:
                return False
            if state["grid"][r][c] is not None:
                return False
        return True

    def has_any_fit(shape):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if can_place(shape, r, c):
                    return True
        return False

    def generate_tray():
        colors = theme()["blocks"]
        chosen = None
        for _ in range(40):
            cand = [random.choice(SHAPES) for _ in range(3)]
            if any(has_any_fit(s) for s in cand):
                chosen = cand
                break
        if chosen is None:
            fitting = [s for s in SHAPES if has_any_fit(s)]
            if fitting:
                chosen = [random.choice(fitting), random.choice(SHAPES), random.choice(SHAPES)]
                random.shuffle(chosen)
            else:
                chosen = [random.choice(SHAPES) for _ in range(3)]

        state["tray"] = [
            {"shape": chosen[i], "color": random.choice(colors), "used": False}
            for i in range(3)
        ]
        state["selected_idx"] = None
        check_game_over()

    def check_game_over():
        for item in state["tray"]:
            if not item["used"] and has_any_fit(item["shape"]):
                state["game_over"] = False
                return
        state["game_over"] = True

    def reset_game():
        state["grid"] = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        state["score"] = 0
        state["combo"] = 0
        state["game_over"] = False
        generate_tray()

    def clear_full_lines():
        full_rows = [r for r in range(GRID_SIZE) if all(state["grid"][r][c] is not None for c in range(GRID_SIZE))]
        full_cols = [c for c in range(GRID_SIZE) if all(state["grid"][r][c] is not None for r in range(GRID_SIZE))]
        lines = len(full_rows) + len(full_cols)
        if lines == 0:
            state["combo"] = 0
            return 0

        state["combo"] += 1
        for r in full_rows:
            for c in range(GRID_SIZE):
                state["grid"][r][c] = None
        for c in full_cols:
            for r in range(GRID_SIZE):
                state["grid"][r][c] = None

        gained = lines * 100 * lines * state["combo"]
        state["score"] += gained
        return gained

    def try_place_at(r, c):
        idx = state["selected_idx"]
        if idx is None or idx >= len(state["tray"]):
            return False
        piece = state["tray"][idx]
        if piece["used"] or not can_place(piece["shape"], r, c):
            return False

        for dr, dc in piece["shape"]:
            state["grid"][r + dr][c + dc] = piece["color"]

        state["score"] += len(piece["shape"]) * 10
        piece["used"] = True
        state["selected_idx"] = None
        clear_full_lines()

        if state["score"] > data["best"]:
            data["best"] = state["score"]
            write_save(save_path, data)

        if all(p["used"] for p in state["tray"]):
            generate_tray()
        else:
            check_game_over()
        return True

    def make_block_tile(col, size=34, ghost=False):
        return ft.Container(
            width=size,
            height=size,
            border_radius=7,
            bgcolor=col,
            opacity=0.38 if ghost else 1.0,
            border=ft.border.all(1, "#FFFFFF44"),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
        )

    def make_piece_preview(piece, idx, is_selected):
        shape = piece["shape"]
        max_r = max(r for r, _ in shape) + 1
        max_c = max(c for _, c in shape) + 1
        mini = 18
        gap = 2
        shape_set = set(shape)

        rows = []
        for r in range(max_r):
            row_tiles = []
            for c in range(max_c):
                if (r, c) in shape_set:
                    row_tiles.append(
                        ft.Container(
                            width=mini,
                            height=mini,
                            border_radius=4,
                            bgcolor=piece["color"],
                        )
                    )
                else:
                    row_tiles.append(ft.Container(width=mini, height=mini))
            rows.append(ft.Row(row_tiles, spacing=gap, tight=True))

        def on_tap(e, i=idx):
            if piece["used"]:
                return
            state["selected_idx"] = None if state["selected_idx"] == i else i
            render()

        return ft.Container(
            content=ft.Column(rows, spacing=gap, tight=True),
            padding=8,
            border_radius=12,
            bgcolor=theme()["empty"] if is_selected else "transparent",
            border=ft.border.all(2, theme()["accent"] if is_selected else "transparent"),
            opacity=0.15 if piece["used"] else 1.0,
            on_click=on_tap,
        )

    def build_menu():
        t = theme()
        return ft.Container(
            expand=True,
            bgcolor=t["bg"],
            padding=24,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Text("BLOCK", size=46, weight=ft.FontWeight.BOLD, color=t["accent"]),
                    ft.Text("BLAST", size=46, weight=ft.FontWeight.BOLD, color=t["gold"]),
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=24, vertical=12),
                        border_radius=14,
                        bgcolor=t["panel"],
                        content=ft.Text(f"РЕКОРД: {data['best']}", size=20, weight=ft.FontWeight.BOLD, color=t["gold"]),
                    ),
                    ft.Container(height=10),
                    ft.ElevatedButton(
                        "ИГРАТЬ",
                        width=240,
                        height=54,
                        bgcolor="#38D982",
                        color="#FFFFFF",
                        on_click=lambda e: (reset_game(), setattr_screen("GAME")),
                    ),
                    ft.ElevatedButton(
                        "НАСТРОЙКИ",
                        width=240,
                        height=50,
                        bgcolor=t["panel"],
                        color=t["text"],
                        on_click=lambda e: (state.update({"prev_screen": "MENU"}), setattr_screen("SETTINGS")),
                    ),
                ],
            ),
        )

    def build_settings():
        t = theme()
        track_name = TRACKS[data["track_idx"] % len(TRACKS)]

        def cycle_theme(e):
            names = list(THEMES.keys())
            data["theme"] = names[(names.index(data["theme"]) + 1) % len(names)]
            write_save(save_path, data)
            render()

        def cycle_track(e):
            data["track_idx"] = (data["track_idx"] + 1) % len(TRACKS)
            write_save(save_path, data)
            render()

        def toggle_sound(e):
            data["sound_on"] = not data["sound_on"]
            write_save(save_path, data)
            render()

        def toggle_ghost(e):
            data["show_ghost"] = not data["show_ghost"]
            write_save(save_path, data)
            render()

        return ft.Container(
            expand=True,
            bgcolor=t["bg"],
            padding=20,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
                controls=[
                    ft.Text("НАСТРОЙКИ", size=30, weight=ft.FontWeight.BOLD, color=t["text"]),
                    ft.Container(
                        padding=18,
                        border_radius=16,
                        bgcolor=t["panel"],
                        width=340,
                        content=ft.Column(
                            spacing=12,
                            controls=[
                                ft.ElevatedButton(f"Тема: {data['theme']}", width=300, height=46, bgcolor=t["empty"], color=t["text"], on_click=cycle_theme),
                                ft.ElevatedButton(f"Мелодия: {track_name}", width=300, height=46, bgcolor=t["empty"], color=t["text"], on_click=cycle_track),
                                ft.ElevatedButton(f"Звук и музыка: {'ВКЛ' if data['sound_on'] else 'ВЫКЛ'}", width=300, height=46, bgcolor=t["empty"], color=t["text"], on_click=toggle_sound),
                                ft.ElevatedButton(f"Подсказка: {'ВКЛ' if data['show_ghost'] else 'ВЫКЛ'}", width=300, height=46, bgcolor=t["empty"], color=t["text"], on_click=toggle_ghost),
                            ],
                        ),
                    ),
                    ft.ElevatedButton(
                        "ГОТОВО",
                        width=220,
                        height=50,
                        bgcolor=t["accent"],
                        color="#FFFFFF",
                        on_click=lambda e: setattr_screen(state["prev_screen"]),
                    ),
                ],
            ),
        )

    def build_game(paused=False):
        t = theme()
        ghost_cells = {}
        if data["show_ghost"] and state["selected_idx"] is not None:
            piece = state["tray"][state["selected_idx"]]
            if not piece["used"]:
                # Подсвечиваем первую доступную позицию или любую подходящую на поле
                for r in range(GRID_SIZE):
                    for c in range(GRID_SIZE):
                        if can_place(piece["shape"], r, c):
                            for dr, dc in piece["shape"]:
                                ghost_cells[(r + dr, c + dc)] = piece["color"]
                            break
                    if ghost_cells:
                        break

        grid_rows = []
        for r in range(GRID_SIZE):
            row_controls = []
            for c in range(GRID_SIZE):
                cell_col = state["grid"][r][c]
                ghost_col = ghost_cells.get((r, c))

                def cell_click(e, rr=r, cc=c):
                    if state["game_over"] or paused:
                        return
                    if try_place_at(rr, cc):
                        render()

                if cell_col is not None:
                    tile = make_block_tile(cell_col, size=36, ghost=False)
                elif ghost_col is not None:
                    tile = make_block_tile(ghost_col, size=36, ghost=True)
                else:
                    tile = ft.Container(
                        width=36,
                        height=36,
                        border_radius=7,
                        bgcolor=t["empty"],
                    )

                row_controls.append(ft.GestureDetector(content=tile, on_tap=cell_click))
            grid_rows.append(ft.Row(row_controls, spacing=4, alignment=ft.MainAxisAlignment.CENTER))

        tray_controls = [
            make_piece_preview(p, i, state["selected_idx"] == i)
            for i, p in enumerate(state["tray"])
        ]

        main_col = ft.Column(
            expand=True,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    padding=ft.padding.only(left=18, right=18, top=16),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(f"РЕКОРД: {data['best']}", size=15, weight=ft.FontWeight.BOLD, color=t["gold"]),
                                    ft.IconButton(icon=ft.Icons.PAUSE, icon_color=t["text"], on_click=lambda e: setattr_screen("PAUSE")),
                                ],
                            ),
                            ft.Text(str(state["score"]), size=38, weight=ft.FontWeight.BOLD, color=t["text"]),
                            ft.Text(
                                f"COMBO x{state['combo']}!" if state["combo"] > 1 else "Нажми фигуру и тапни на поле",
                                size=13,
                                color=t["accent"] if state["combo"] > 1 else t["muted"],
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    padding=10,
                    border_radius=16,
                    bgcolor=t["panel"],
                    content=ft.Column(grid_rows, spacing=4, tight=True),
                ),
                ft.Container(
                    padding=ft.padding.only(bottom=22, left=12, right=12),
                    height=130,
                    alignment=ft.alignment.center,
                    content=ft.Row(tray_controls, alignment=ft.MainAxisAlignment.SPACE_EVENLY, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ),
            ],
        )

        overlays = [main_col]

        if state["game_over"]:
            overlays.append(
                ft.Container(
                    expand=True,
                    bgcolor="#0A0C16CC",
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=14,
                        controls=[
                            ft.Text("НЕТ ХОДОВ!", size=34, weight=ft.FontWeight.BOLD, color="#FF5A69"),
                            ft.Text(f"Счёт: {state['score']}", size=22, color=t["text"]),
                            ft.ElevatedButton(
                                "СЫГРАТЬ СНОВА",
                                bgcolor="#38D982",
                                color="#FFFFFF",
                                on_click=lambda e: (reset_game(), render()),
                            ),
                        ],
                    ),
                )
            )

        if paused:
            overlays.append(
                ft.Container(
                    expand=True,
                    bgcolor="#0A0C16CC",
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=14,
                        controls=[
                            ft.Text("ПАУЗА", size=34, weight=ft.FontWeight.BOLD, color=t["text"]),
                            ft.ElevatedButton("ПРОДОЛЖИТЬ", width=220, height=48, bgcolor="#38D982", color="#FFFFFF", on_click=lambda e: setattr_screen("GAME")),
                            ft.ElevatedButton("ЗАНОВО", width=220, height=48, bgcolor=t["accent"], color="#FFFFFF", on_click=lambda e: (reset_game(), setattr_screen("GAME"))),
                            ft.ElevatedButton("НАСТРОЙКИ", width=220, height=48, bgcolor=t["panel"], color=t["text"], on_click=lambda e: (state.update({"prev_screen": "PAUSE"}), setattr_screen("SETTINGS"))),
                            ft.ElevatedButton("В МЕНЮ", width=220, height=48, bgcolor="#EB525F", color="#FFFFFF", on_click=lambda e: setattr_screen("MENU")),
                        ],
                    ),
                )
            )

        return ft.Container(expand=True, bgcolor=t["bg"], content=ft.Stack(overlays, expand=True))

    def setattr_screen(name):
        state["screen"] = name
        render()

    def render():
        page.controls.clear()
        scr = state["screen"]
        if scr == "MENU":
            page.add(build_menu())
        elif scr == "SETTINGS":
            page.add(build_settings())
        elif scr == "PAUSE":
            page.add(build_game(paused=True))
        else:
            page.add(build_game(paused=False))
        page.update()

    render()


if __name__ == "__main__":
    ft.app(target=main)