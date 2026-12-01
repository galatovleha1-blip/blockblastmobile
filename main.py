import array
import base64
import io
import math
import random
import struct
import wave
import flet as ft
import flet_audio as fta

GRID_SIZE = 8

SHAPES = [
    [(0, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (1, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (1, 0), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(0, 1), (1, 1), (2, 1), (2, 0)],
    [(0, 0), (0, 1), (0, 2), (1, 1)],
    [(0, 1), (1, 0), (1, 1), (1, 2)],
    [(0, 0), (0, 1), (1, 1), (1, 2)],
    [(0, 1), (0, 2), (1, 0), (1, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)],
]

BLOCK_COLORS = [
    "#FF595E",
    "#FFCA3A",
    "#8AC926",
    "#1982C4",
    "#9B5DE5",
    "#FF924C",
]

LEVELS = [
    {"level": 1, "title": "Разминка", "target_score": 250, "max_moves": 14, "preset": []},
    {"level": 2, "title": "Уголки", "target_score": 350, "max_moves": 15, "preset": [(0, 0), (0, 7), (7, 0), (7, 7)]},
    {"level": 3, "title": "Центр поля", "target_score": 450, "max_moves": 15, "preset": [(3, 3), (3, 4), (4, 3), (4, 4)]},
    {"level": 4, "title": "Две полосы", "target_score": 550, "max_moves": 16, "preset": [(1, 2), (1, 3), (1, 4), (6, 3), (6, 4), (6, 5)]},
    {"level": 5, "title": "Крест", "target_score": 650, "max_moves": 16, "preset": [(2, 3), (3, 2), (3, 3), (3, 4), (4, 3), (5, 3)]},
    {"level": 6, "title": "Колонны", "target_score": 750, "max_moves": 17, "preset": [(1, 1), (2, 1), (3, 1), (4, 6), (5, 6), (6, 6)]},
    {"level": 7, "title": "Ступеньки", "target_score": 850, "max_moves": 17, "preset": [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6)]},
    {"level": 8, "title": "Рамка", "target_score": 950, "max_moves": 18, "preset": [(1, 1), (1, 2), (1, 5), (1, 6), (6, 1), (6, 2), (6, 5), (6, 6)]},
    {"level": 9, "title": "Острова", "target_score": 1100, "max_moves": 18, "preset": [(0, 3), (0, 4), (3, 0), (4, 0), (3, 7), (4, 7), (7, 3), (7, 4)]},
    {"level": 10, "title": "Юбилейный барьер", "target_score": 1250, "max_moves": 19, "preset": [(2, 2), (2, 5), (3, 3), (3, 4), (4, 3), (4, 4), (5, 2), (5, 5)]},
    {"level": 11, "title": "Зигзаг", "target_score": 1400, "max_moves": 19, "preset": [(1, 0), (1, 1), (2, 2), (2, 3), (3, 4), (3, 5), (4, 6), (4, 7)]},
    {"level": 12, "title": "Коридоры", "target_score": 1550, "max_moves": 20, "preset": [(0, 2), (1, 2), (2, 2), (5, 5), (6, 5), (7, 5)]},
    {"level": 13, "title": "Алмаз", "target_score": 1700, "max_moves": 20, "preset": [(1, 3), (2, 2), (2, 4), (3, 1), (3, 5), (4, 1), (4, 5), (5, 2), (5, 4), (6, 3)]},
    {"level": 14, "title": "Блокпост", "target_score": 1850, "max_moves": 21, "preset": [(2, 1), (2, 2), (2, 3), (5, 4), (5, 5), (5, 6), (3, 6), (4, 1)]},
    {"level": 15, "title": "Сетка", "target_score": 2000, "max_moves": 21, "preset": [(1, 1), (1, 4), (1, 6), (4, 1), (4, 3), (4, 6), (6, 1), (6, 4), (6, 6)]},
    {"level": 16, "title": "Лабиринт", "target_score": 2200, "max_moves": 22, "preset": [(0, 1), (1, 1), (2, 1), (2, 2), (5, 5), (5, 6), (6, 6), (7, 6)]},
    {"level": 17, "title": "Крылья", "target_score": 2400, "max_moves": 22, "preset": [(2, 0), (3, 0), (3, 1), (2, 7), (3, 7), (3, 6), (5, 2), (5, 5)]},
    {"level": 18, "title": "Уплотнение", "target_score": 2650, "max_moves": 23, "preset": [(1, 2), (1, 3), (2, 5), (3, 1), (4, 6), (5, 2), (6, 4), (6, 5)]},
    {"level": 19, "title": "Почти финал", "target_score": 2900, "max_moves": 24, "preset": [(1, 1), (1, 6), (2, 3), (2, 4), (3, 2), (3, 5), (4, 2), (4, 5), (5, 3), (5, 4), (6, 1), (6, 6)]},
    {"level": 20, "title": "Мастер Block Blast", "target_score": 3200, "max_moves": 25, "preset": [(0, 0), (0, 7), (2, 2), (2, 3), (2, 4), (2, 5), (5, 2), (5, 3), (5, 4), (5, 5), (7, 0), (7, 7)]},
]


def _synth_wav_base64(freqs, duration, wave_type="sine", slide=0.0, sample_rate=22050):
    n_samples = max(1, int(sample_rate * duration))
    pcm = array.array("h", [0] * n_samples)
    two_pi = 2.0 * math.pi
    for i in range(n_samples):
        t = i / sample_rate
        env = math.sin(math.pi * min(1.0, t / 0.015)) * ((1.0 - t / duration) ** 1.4)
        val = 0.0
        for f in freqs:
            curr_f = max(40.0, f + slide * t)
            if wave_type == "sine":
                val += math.sin(two_pi * curr_f * t)
            else:
                val += 2.0 * abs(2.0 * ((curr_f * t) % 1.0) - 1.0) - 1.0
        sample = (val / len(freqs)) * env * 14500
        pcm[i] = max(-32767, min(32767, int(sample)))

    wav_buf = io.BytesIO()
    with wave.open(wav_buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return base64.b64encode(wav_buf.getvalue()).decode("ascii")


SFX_B64 = {
    "click": _synth_wav_base64([680, 920], 0.055, "sine", slide=240),
    "pick": _synth_wav_base64([420], 0.06, "sine", slide=800),
    "place": _synth_wav_base64([240, 360], 0.10, "triangle", slide=-350),
    "clear": _synth_wav_base64([523.25, 659.25, 783.99, 1046.5], 0.28, "sine", slide=120),
    "combo": _synth_wav_base64([587.33, 880.0, 1174.66], 0.36, "triangle", slide=220),
    "win": _synth_wav_base64([523.25, 659.25, 783.99, 1046.5, 1318.5], 0.42, "sine", slide=160),
    "gameover": _synth_wav_base64([330, 293.66, 246.94], 0.45, "triangle", slide=-150),
}


def main(page: ft.Page):
    page.title = "Block Blast"
    page.bgcolor = "#12151C"
    page.padding = 16
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    sfx_enabled = True
    mode = "menu"
    current_level_idx = 0
    unlocked_level = 1
    score = 0
    best_classic_score = 0
    moves_used = 0
    selected_piece_idx = None
    game_over = False
    level_won = False
    status_text = ""

    board = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    tray_pieces = []

    audio_players = {}
    for key, b64_data in SFX_B64.items():
        player = fta.Audio(src=b64_data, src_base64=True, autoplay=False)
        audio_players[key] = player
        page.overlay.append(player)

    def play_sfx(key: str, message: str = ""):
        nonlocal status_text
        if sfx_enabled:
            if message:
                status_text = message
            player = audio_players.get(key)
            if player is not None:
                try:
                    player.play()
                except Exception:
                    pass
        else:
            status_text = ""

    score_label = ft.Text(size=18, weight=ft.FontWeight.BOLD, color="#FFFFFF")
    subinfo_label = ft.Text(size=14, color="#A0A8B8")
    status_label = ft.Text(size=14, weight=ft.FontWeight.W_600, color="#FFD166")
    board_column = ft.Column(spacing=4)
    tray_row = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=14, wrap=True)
    content_area = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12, expand=True)

    def random_piece():
        return {"cells": random.choice(SHAPES), "color": random.choice(BLOCK_COLORS)}

    def refill_tray_if_needed():
        nonlocal tray_pieces
        if all(p is None for p in tray_pieces):
            tray_pieces = [random_piece() for _ in range(3)]

    def can_place(cells, r0, c0):
        for dr, dc in cells:
            r = r0 + dr
            c = c0 + dc
            if r < 0 or r >= GRID_SIZE or c < 0 or c >= GRID_SIZE:
                return False
            if board[r][c] is not None:
                return False
        return True

    def any_move_possible():
        for piece in tray_pieces:
            if piece is None:
                continue
            for r in range(GRID_SIZE):
                for c in range(GRID_SIZE):
                    if can_place(piece["cells"], r, c):
                        return True
        return False

    def clear_completed_lines():
        rows_to_clear = [
            r for r in range(GRID_SIZE) if all(board[r][c] is not None for c in range(GRID_SIZE))
        ]
        cols_to_clear = [
            c for c in range(GRID_SIZE) if all(board[r][c] is not None for r in range(GRID_SIZE))
        ]
        for r in rows_to_clear:
            for c in range(GRID_SIZE):
                board[r][c] = None
        for c in cols_to_clear:
            for r in range(GRID_SIZE):
                board[r][c] = None
        return len(rows_to_clear) + len(cols_to_clear)

    def check_game_state():
        nonlocal game_over, level_won, unlocked_level, best_classic_score
        if mode == "classic":
            if score > best_classic_score:
                best_classic_score = score
            if not any_move_possible():
                game_over = True
                play_sfx("gameover")
        elif mode == "level":
            cfg = LEVELS[current_level_idx]
            if score >= cfg["target_score"]:
                level_won = True
                play_sfx("win")
                if cfg["level"] >= unlocked_level and cfg["level"] < len(LEVELS):
                    unlocked_level = cfg["level"] + 1
            elif moves_used >= cfg["max_moves"] or not any_move_possible():
                game_over = True
                play_sfx("gameover")

    def place_selected_piece(r0, c0):
        nonlocal score, moves_used, selected_piece_idx
        if game_over or level_won or selected_piece_idx is None:
            return
        piece = tray_pieces[selected_piece_idx]
        if piece is None or not can_place(piece["cells"], r0, c0):
            return

        for dr, dc in piece["cells"]:
            board[r0 + dr][c0 + dc] = piece["color"]

        placed_blocks = len(piece["cells"])
        lines_cleared = clear_completed_lines()
        earned = (
            placed_blocks * 10 + lines_cleared * 100 + (lines_cleared - 1) * 50
            if lines_cleared > 0
            else placed_blocks * 10
        )
        score += earned
        moves_used += 1
        tray_pieces[selected_piece_idx] = None
        selected_piece_idx = None

        if lines_cleared > 1:
            play_sfx("combo", f"Комбо! Линий: {lines_cleared} (+{earned})")
        elif lines_cleared == 1:
            play_sfx("clear", f"Линия очищена! (+{earned})")
        else:
            play_sfx("place", f"+{earned} очков")

        refill_tray_if_needed()
        check_game_state()
        render()

    def start_classic():
        nonlocal mode, board, tray_pieces, score, moves_used, selected_piece_idx, game_over, level_won, status_text
        play_sfx("click")
        mode = "classic"
        board = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        tray_pieces = [random_piece() for _ in range(3)]
        score = 0
        moves_used = 0
        selected_piece_idx = None
        game_over = False
        level_won = False
        status_text = ""
        render()

    def start_level(idx: int):
        nonlocal mode, current_level_idx, board, tray_pieces, score, moves_used, selected_piece_idx, game_over, level_won, status_text
        play_sfx("click")
        mode = "level"
        current_level_idx = idx
        cfg = LEVELS[idx]
        board = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for idx_cell, (pr, pc) in enumerate(cfg["preset"]):
            board[pr][pc] = BLOCK_COLORS[idx_cell % len(BLOCK_COLORS)]
        tray_pieces = [random_piece() for _ in range(3)]
        score = 0
        moves_used = 0
        selected_piece_idx = None
        game_over = False
        level_won = False
        status_text = ""
        render()

    def toggle_sfx(e=None):
        nonlocal sfx_enabled
        sfx_enabled = not sfx_enabled
        if sfx_enabled:
            play_sfx("click")
        render()

    def go_menu(e=None):
        nonlocal mode
        play_sfx("click")
        mode = "menu"
        render()

    def build_board_ui():
        rows = []
        for r in range(GRID_SIZE):
            cells = []
            for c in range(GRID_SIZE):
                color = board[r][c]
                cells.append(
                    ft.Container(
                        width=36,
                        height=36,
                        border_radius=6,
                        bgcolor=color if color else "#1E2430",
                        border=ft.border.all(1, "#2D3648"),
                        on_click=lambda _, rr=r, cc=c: place_selected_piece(rr, cc),
                    )
                )
            rows.append(ft.Row(cells, spacing=4, alignment=ft.MainAxisAlignment.CENTER))
        board_column.controls = rows

    def build_piece_mini(piece):
        max_r = max(dr for dr, _ in piece["cells"]) + 1
        max_c = max(dc for _, dc in piece["cells"]) + 1
        cell_set = set(piece["cells"])
        grid_rows = []
        for r in range(max_r):
            row_items = []
            for c in range(max_c):
                filled = (r, c) in cell_set
                row_items.append(
                    ft.Container(
                        width=18,
                        height=18,
                        border_radius=3,
                        bgcolor=piece["color"] if filled else "transparent",
                    )
                )
            grid_rows.append(ft.Row(row_items, spacing=2))
        return ft.Column(grid_rows, spacing=2)

    def select_piece(idx):
        nonlocal selected_piece_idx
        if game_over or level_won or tray_pieces[idx] is None:
            return
        selected_piece_idx = None if selected_piece_idx == idx else idx
        play_sfx("pick")
        render()

    def build_tray_ui():
        items = []
        for idx, piece in enumerate(tray_pieces):
            if piece is None:
                items.append(
                    ft.Container(
                        width=88,
                        height=88,
                        border_radius=10,
                        bgcolor="#181C26",
                        border=ft.border.all(1, "#242A38"),
                    )
                )
            else:
                is_selected = selected_piece_idx == idx
                items.append(
                    ft.Container(
                        padding=10,
                        border_radius=10,
                        bgcolor="#232B3B" if is_selected else "#1A202C",
                        border=ft.border.all(2, "#4CC9F0" if is_selected else "#2E374A"),
                        on_click=lambda _, i=idx: select_piece(i),
                        content=build_piece_mini(piece),
                    )
                )
        tray_row.controls = items

    def render_menu():
        level_buttons = []
        for idx, cfg in enumerate(LEVELS):
            lvl_num = cfg["level"]
            is_open = lvl_num <= unlocked_level
            level_buttons.append(
                ft.ElevatedButton(
                    text=f"{lvl_num}. {cfg['title']} ({cfg['target_score']})",
                    disabled=not is_open,
                    on_click=lambda _, i=idx: start_level(i),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        padding=12,
                    ),
                )
            )

        content_area.controls = [
            ft.Text("BLOCK BLAST", size=28, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            ft.Text("Звуки кликов • Без фоновой музыки • 20 уровней", size=13, color="#9AA4B8"),
            ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=12,
                controls=[
                    ft.ElevatedButton(
                        text=f"Классика (Рекорд: {best_classic_score})",
                        on_click=lambda _: start_classic(),
                        style=ft.ButtonStyle(
                            bgcolor="#2B6CB0",
                            color="#FFFFFF",
                            padding=14,
                            shape=ft.RoundedRectangleBorder(radius=12),
                        ),
                    ),
                    ft.OutlinedButton(
                        text=f"Звуки: {'ВКЛ' if sfx_enabled else 'ВЫКЛ'}",
                        on_click=toggle_sfx,
                    ),
                ],
            ),
            ft.Divider(color="#262E3D"),
            ft.Text(f"Режим уровней (открыто: {unlocked_level} из {len(LEVELS)})", size=18, weight=ft.FontWeight.BOLD),
            ft.Column(
                controls=level_buttons,
                spacing=8,
                scroll=ft.ScrollMode.AUTO,
                height=340,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ]

    def render_game():
        build_board_ui()
        build_tray_ui()

        if mode == "classic":
            score_label.value = f"Очки: {score}  |  Рекорд: {best_classic_score}"
            subinfo_label.value = f"Классический режим • Ходов: {moves_used}"
        else:
            cfg = LEVELS[current_level_idx]
            score_label.value = f"Очки: {score} / {cfg['target_score']}"
            subinfo_label.value = (
                f"Уровень {cfg['level']}: {cfg['title']} • "
                f"Ходов осталось: {max(0, cfg['max_moves'] - moves_used)}"
            )

        status_label.value = status_text

        banner_controls = []
        if level_won:
            next_btn = None
            if current_level_idx + 1 < len(LEVELS):
                next_btn = ft.ElevatedButton(
                    text="Следующий уровень",
                    on_click=lambda _: start_level(current_level_idx + 1),
                )
            banner_controls = [
                ft.Text("Уровень пройден!", size=20, weight=ft.FontWeight.BOLD, color="#8AC926"),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                    controls=[b for b in [next_btn, ft.OutlinedButton("К уровням", on_click=go_menu)] if b is not None],
                ),
            ]
        elif game_over:
            banner_controls = [
                ft.Text("Раунд окончен", size=20, weight=ft.FontWeight.BOLD, color="#FF595E"),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                    controls=[
                        ft.ElevatedButton(
                            text="Играть снова",
                            on_click=lambda _: start_classic() if mode == "classic" else start_level(current_level_idx),
                        ),
                        ft.OutlinedButton("В меню", on_click=go_menu),
                    ],
                ),
            ]

        content_area.controls = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.TextButton("← Меню", on_click=go_menu),
                    ft.TextButton(
                        f"Звуки: {'ВКЛ' if sfx_enabled else 'ВЫКЛ'}",
                        on_click=toggle_sfx,
                    ),
                ],
            ),
            score_label,
            subinfo_label,
            status_label,
            board_column,
            ft.Text("Выбери фигуру и нажми на поле:", size=13, color="#A0A8B8"),
            tray_row,
            *banner_controls,
        ]

    def render():
        if mode == "menu":
            render_menu()
        else:
            render_game()
        page.update()

    page.add(content_area)
    render()


if __name__ == "__main__":
    ft.run(main)
