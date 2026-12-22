import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import threading

# ==================== ЗВУК ====================
try:
    import winsound
    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False

# ==================== МУЗЫКАЛЬНЫЕ ДАННЫЕ ====================

NOTE_NAMES_RU = {
    'C': 'До', 'D': 'Ре', 'E': 'Ми', 'F': 'Фа', 'G': 'Соль', 'A': 'Ля', 'B': 'Си'
}

FREQ = {
    'C3': 130.81, 'C#3': 138.59, 'D3': 146.83, 'D#3': 155.56, 'E3': 164.81,
    'F3': 174.61, 'F#3': 185.00, 'G3': 196.00, 'G#3': 207.65, 'A3': 220.00,
    'A#3': 233.08, 'B3': 246.94,
    'C4': 261.63, 'C#4': 277.18, 'D4': 293.66, 'D#4': 311.13, 'E4': 329.63,
    'F4': 349.23, 'F#4': 369.99, 'G4': 392.00, 'G#4': 415.30, 'A4': 440.00,
    'A#4': 466.16, 'B4': 493.88,
    'C5': 523.25, 'C#5': 554.37, 'D5': 587.33, 'D#5': 622.25, 'E5': 659.25,
    'F5': 698.46, 'F#5': 739.99, 'G5': 783.99, 'G#5': 830.61, 'A5': 880.00,
    'A#5': 932.33, 'B5': 987.77,
    'C6': 1046.50,
}

TREBLE_BASE = [
    ('A', 3, -4), ('B', 3, -3),
    ('C', 4, -2), ('D', 4, -1), ('E', 4, 0), ('F', 4, 1), ('G', 4, 2),
    ('A', 4, 3), ('B', 4, 4),
    ('C', 5, 5), ('D', 5, 6), ('E', 5, 7), ('F', 5, 8), ('G', 5, 9),
    ('A', 5, 10), ('B', 5, 11),
    ('C', 6, 12),
]

SHARPABLE = {'C', 'D', 'F', 'G', 'A'}
FLATABLE = {'D', 'E', 'G', 'A', 'B'}


def build_note_list(with_accidentals=False):
    result = []
    for letter, octave, offset in TREBLE_BASE:
        result.append((letter, octave, offset, None))
        if with_accidentals:
            if letter in SHARPABLE:
                result.append((letter, octave, offset, 'sharp'))
            if letter in FLATABLE:
                result.append((letter, octave, offset, 'flat'))
    return result


TREBLE_NOTES = build_note_list(with_accidentals=False)
TREBLE_NOTES_ACC = build_note_list(with_accidentals=True)

DURATIONS = [
    ('Целая', 4, 'whole', 1.6),
    ('Половинная', 2, 'half', 0.9),
    ('Четвертная', 1, 'quarter', 0.5),
    ('Восьмая', 0.5, 'eighth', 0.25),
]


def choose_note(pool, with_accidentals):
    if not with_accidentals:
        return random.choice(pool)
    naturals = [n for n in pool if n[3] is None]
    accidentals = [n for n in pool if n[3] is not None]
    if not accidentals:
        return random.choice(naturals) if naturals else random.choice(pool)
    if not naturals:
        return random.choice(accidentals)
    if random.random() < 0.7:
        return random.choice(naturals)
    else:
        return random.choice(accidentals)


def choose_interval_example(examples):
    clean = [ex for ex in examples
             if ex[0][3] is None and ex[1][3] is None]
    with_acc = [ex for ex in examples
                if ex[0][3] is not None or ex[1][3] is not None]
    if not with_acc:
        return random.choice(clean) if clean else random.choice(examples)
    if not clean:
        return random.choice(with_acc)
    if random.random() < 0.7:
        return random.choice(clean)
    else:
        return random.choice(with_acc)


# ==================== ИНТЕРВАЛЫ ====================

INTERVALS = [
    ('ч1', 0), ('м2', 1), ('б2', 2), ('м3', 3), ('б3', 4),
    ('ч4', 5), ('ч5', 7), ('м6', 8), ('б6', 9), ('м7', 10),
    ('б7', 11), ('ч8', 12),
]

INTERVAL_DEGREE = {
    'ч1': 0, 'м2': 1, 'б2': 1, 'м3': 2, 'б3': 2, 'ч4': 3,
    'ч5': 4, 'м6': 5, 'б6': 5, 'м7': 6, 'б7': 6, 'ч8': 7,
}

LETTERS_ORDER = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
LETTER_TO_SEMITONE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def note_semitones(letter, octave):
    return octave * 12 + LETTER_TO_SEMITONE[letter]


def build_interval_examples(notes_pool, max_top_octave=6):
    result = []
    for lower in notes_pool:
        l_letter, l_oct, l_off, l_acc = lower
        l_semi = note_semitones(l_letter, l_oct)

        l_acc_shift = 0
        if l_acc == 'sharp':
            l_acc_shift = 1
        elif l_acc == 'flat':
            l_acc_shift = -1

        for name, semis in INTERVALS:
            deg = INTERVAL_DEGREE[name]
            l_idx = LETTERS_ORDER.index(l_letter)
            u_idx = (l_idx + deg) % 7
            u_letter = LETTERS_ORDER[u_idx]
            u_oct = l_oct + (l_idx + deg) // 7
            if u_oct > max_top_octave:
                continue

            base_semi = note_semitones(u_letter, u_oct) - l_semi
            delta = semis - base_semi + l_acc_shift

            if delta == 0:
                u_acc = None
            elif delta == 1:
                u_acc = 'sharp'
            elif delta == -1:
                u_acc = 'flat'
            else:
                continue

            found = None
            for n in notes_pool:
                if n[0] == u_letter and n[1] == u_oct and n[3] == u_acc:
                    found = n
                    break
            if found is None:
                continue

            u_offset = None
            for b in TREBLE_BASE:
                if b[0] == u_letter and b[1] == u_oct:
                    u_offset = b[2]
                    break
            if u_offset is None:
                continue

            upper_note = (u_letter, u_oct, u_offset, u_acc)
            result.append((lower, upper_note, name))

    return result


# ==================== РИСОВАНИЕ ====================

class NoteCanvas(tk.Canvas):
    def __init__(self, parent, width=700, height=180, bg='white'):
        super().__init__(parent, width=width, height=height, bg=bg)
        self.current_note = None
        self.current_duration = None
        self.current_interval = None
        self.show_item = False
        self.draw_staff()

    def draw_staff(self):
        self.delete('all')
        w = int(self['width'])
        h = int(self['height'])
        ls = 12
        start_y = h // 2 - 2 * ls
        self.line_spacing = ls
        self.start_y = start_y

        for i in range(5):
            y = start_y + i * ls
            self.create_line(40, y, w - 20, y, width=1.5, fill='black')

        if self.show_item:
            if self.current_interval:
                self.draw_note_pair(self.current_interval)
            elif self.current_note:
                self.draw_note(self.current_note, self.current_duration)

    def get_note_y(self, note):
        letter, octave, offset, acc = note
        ls = self.line_spacing
        base_y = self.start_y + 4 * ls
        return base_y - offset * (ls / 2)

    def draw_single_note(self, note, duration, x, y):
        letter, octave, offset, acc = note
        ls = self.line_spacing

        if offset > 8:
            for extra in range(10, offset + 1, 2):
                ey = self.start_y + 4 * ls - extra * (ls / 2)
                self.create_line(x - 15, ey, x + 15, ey, width=1.5)
        if offset < 0:
            for extra in range(-2, offset - 1, -2):
                ey = self.start_y + 4 * ls - extra * (ls / 2)
                self.create_line(x - 15, ey, x + 15, ey, width=1.5)

        if acc == 'sharp':
            self.create_text(x - 22, y, text='♯',
                             font=('Arial', 16, 'bold'), fill='black')
        elif acc == 'flat':
            self.create_text(x - 22, y, text='♭',
                             font=('Arial', 16, 'bold'), fill='black')

        dur_type = duration[2] if duration else 'quarter'

        rx, ry = 8, 5.5
        if dur_type in ('whole', 'half'):
            self.create_oval(x - rx, y - ry, x + rx, y + ry,
                             outline='black', width=2.5)
        else:
            self.create_oval(x - rx, y - ry, x + rx, y + ry,
                             fill='black', outline='black')

        if dur_type != 'whole':
            stem_len = 32
            if y > self.start_y + 2 * ls:
                self.create_line(x + rx - 1, y, x + rx - 1, y - stem_len, width=2)
                if dur_type == 'eighth':
                    self.create_line(x + rx - 1, y - stem_len,
                                     x + rx + 10, y - stem_len + 8,
                                     width=2, smooth=True)
            else:
                self.create_line(x - rx + 1, y, x - rx + 1, y + stem_len, width=2)
                if dur_type == 'eighth':
                    self.create_line(x - rx + 1, y + stem_len,
                                     x - rx - 10, y + stem_len - 8,
                                     width=2, smooth=True)

    def draw_note(self, note, duration):
        x = int(self['width']) // 2
        y = self.get_note_y(note)
        self.draw_single_note(note, duration, x, y)

    def draw_note_pair(self, interval):
        lower, upper = interval
        ls = self.line_spacing
        x = int(self['width']) // 2

        y_l = self.get_note_y(lower)
        y_u = self.get_note_y(upper)

        dy = abs(y_l - y_u)
        if dy < ls:
            x_l = x - 12
            x_u = x + 12
        else:
            x_l = x
            x_u = x + 14 if (upper[3] is not None or lower[3] is not None) else x

        for note, nx in ((lower, x_l), (upper, x_u)):
            offset = note[2]
            if offset > 8:
                for extra in range(10, offset + 1, 2):
                    ey = self.start_y + 4 * ls - extra * (ls / 2)
                    self.create_line(nx - 15, ey, nx + 15, ey, width=1.5)
            if offset < 0:
                for extra in range(-2, offset - 1, -2):
                    ey = self.start_y + 4 * ls - extra * (ls / 2)
                    self.create_line(nx - 15, ey, nx + 15, ey, width=1.5)

        for note, nx in ((lower, x_l), (upper, x_u)):
            acc = note[3]
            ny = self.get_note_y(note)
            if acc == 'sharp':
                self.create_text(nx - 22, ny, text='♯',
                                 font=('Arial', 16, 'bold'), fill='black')
            elif acc == 'flat':
                self.create_text(nx - 22, ny, text='♭',
                                 font=('Arial', 16, 'bold'), fill='black')

        rx, ry = 8, 5.5
        for note, nx in ((lower, x_l), (upper, x_u)):
            ny = self.get_note_y(note)
            self.create_oval(nx - rx, ny - ry, nx + rx, ny + ry,
                             fill='black', outline='black')

        stem_len = 32
        if y_l > self.start_y + 2 * ls:
            self.create_line(x_l + rx - 1, y_l, x_l + rx - 1, y_l - stem_len, width=2)
        else:
            self.create_line(x_l - rx + 1, y_l, x_l - rx + 1, y_l + stem_len, width=2)
        if y_u > self.start_y + 2 * ls:
            self.create_line(x_u + rx - 1, y_u, x_u + rx - 1, y_u - stem_len, width=2)
        else:
            self.create_line(x_u - rx + 1, y_u, x_u - rx + 1, y_u + stem_len, width=2)

    def show_new_note(self, note, duration):
        self.current_note = note
        self.current_duration = duration
        self.current_interval = None
        self.show_item = True
        self.draw_staff()

    def show_new_duration(self, note, duration):
        self.current_note = note
        self.current_duration = duration
        self.current_interval = None
        self.show_item = True
        self.draw_staff()

    def show_new_interval(self, interval):
        self.current_note = None
        self.current_duration = None
        self.current_interval = interval
        self.show_item = True
        self.draw_staff()

    def clear(self):
        self.show_item = False
        self.current_note = None
        self.current_duration = None
        self.current_interval = None
        self.draw_staff()


# ==================== КНОПКИ ВЫБОРА ====================

class BigChoiceButtons(tk.Frame):
    def __init__(self, parent, options, on_select, font_size=10, btn_width=8):
        super().__init__(parent)
        self.options = options
        self.on_select = on_select
        self.buttons = []
        self._font = ('Arial', font_size, 'bold')

        for text in options:
            btn = tk.Button(self, text=text, font=self._font,
                            width=btn_width, height=1,
                            relief='raised', bd=2,
                            bg='#f0f0f0', activebackground='#d0e0ff',
                            command=lambda t=text: self._click(t))
            btn.pack(side='left', padx=2, pady=2)
            self.buttons.append((text, btn))

    def _click(self, text):
        self.on_select(text)

    def set_enabled(self, enabled):
        state = 'normal' if enabled else 'disabled'
        for _, btn in self.buttons:
            btn.config(state=state)

    def flash_correct(self, correct_text):
        for text, btn in self.buttons:
            if text == correct_text:
                btn.config(bg='#a0e0a0', activebackground='#a0e0a0')
            else:
                btn.config(bg='#f0f0f0')

    def reset_colors(self):
        for _, btn in self.buttons:
            btn.config(bg='#f0f0f0', activebackground='#d0e0ff')


class BigChoiceButtonsTwoRows(tk.Frame):
    def __init__(self, parent, options, on_select, font_size=16,
                 btn_width=10, rows=2):
        super().__init__(parent)
        self.options = options
        self.on_select = on_select
        self.buttons = []
        self._font = ('Arial', font_size, 'bold')
        self._rows = rows

        per_row = (len(options) + rows - 1) // rows
        for row_idx in range(rows):
            row_frame = tk.Frame(self)
            row_frame.pack(fill='x', pady=1)
            row_options = options[row_idx * per_row:(row_idx + 1) * per_row]
            inner = tk.Frame(row_frame)
            inner.pack(anchor='center')
            for text in row_options:
                btn = tk.Button(inner, text=text, font=self._font,
                                width=btn_width, height=1,
                                relief='raised', bd=2,
                                bg='#f0f0f0', activebackground='#d0e0ff',
                                command=lambda t=text: self._click(t))
                btn.pack(side='left', padx=3, pady=2)
                self.buttons.append((text, btn))

    def _click(self, text):
        self.on_select(text)

    def set_enabled(self, enabled):
        state = 'normal' if enabled else 'disabled'
        for _, btn in self.buttons:
            btn.config(state=state)

    def flash_correct(self, correct_text):
        for text, btn in self.buttons:
            if text == correct_text:
                btn.config(bg='#a0e0a0', activebackground='#a0e0a0')
            else:
                btn.config(bg='#f0f0f0')

    def reset_colors(self):
        for _, btn in self.buttons:
            btn.config(bg='#f0f0f0', activebackground='#d0e0ff')


# ==================== ПИАНИНО ====================

class PianoTab(tk.Frame):
    WHITE_KEYS = [
        ('C3', 'До'), ('D3', 'Ре'), ('E3', 'Ми'), ('F3', 'Фа'),
        ('G3', 'Соль'), ('A3', 'Ля'), ('B3', 'Си'),
        ('C4', 'До'), ('D4', 'Ре'), ('E4', 'Ми'), ('F4', 'Фа'),
        ('G4', 'Соль'), ('A4', 'Ля'), ('B4', 'Си'),
        ('C5', 'До'), ('D5', 'Ре'), ('E5', 'Ми'), ('F5', 'Фа'),
        ('G5', 'Соль'), ('A5', 'Ля'), ('B5', 'Си'),
    ]

    BLACK_KEYS = [
        ('C#3', 'C3', 'До#'), ('D#3', 'D3', 'Ре#'),
        ('F#3', 'F3', 'Фа#'), ('G#3', 'G3', 'Соль#'), ('A#3', 'A3', 'Ля#'),
        ('C#4', 'C4', 'До#'), ('D#4', 'D4', 'Ре#'),
        ('F#4', 'F4', 'Фа#'), ('G#4', 'G4', 'Соль#'), ('A#4', 'A4', 'Ля#'),
        ('C#5', 'C5', 'До#'), ('D#5', 'D5', 'Ре#'),
        ('F#5', 'F5', 'Фа#'), ('G#5', 'G5', 'Соль#'), ('A#5', 'A5', 'Ля#'),
    ]

    WHITE_WIDTH = 46
    WHITE_HEIGHT = 200
    BLACK_WIDTH = 28
    BLACK_HEIGHT = 120

    def __init__(self, parent):
        super().__init__(parent)
        self.sound_enabled = HAS_SOUND
        self.buttons = {}

        top = ttk.Frame(self, padding=8)
        top.pack(fill='x')
        ttk.Label(top, text="Нажимайте на клавиши — они звучат.",
                  font=('Arial', 12)).pack(side='left')

        if HAS_SOUND:
            self.sound_btn = tk.Button(top, text="🔊 Звук: Вкл",
                                        font=('Arial', 10),
                                        command=self.toggle_sound)
            self.sound_btn.pack(side='right')

        total_width = self.WHITE_WIDTH * len(self.WHITE_KEYS)
        self.keys_frame = tk.Frame(self, bg='#303030', bd=2, relief='sunken')
        self.keys_frame.pack(padx=10, pady=10)

        canvas_width = total_width + 2
        canvas_height = self.WHITE_HEIGHT + 2
        self.piano_canvas = tk.Canvas(self.keys_frame,
                                       width=canvas_width,
                                       height=canvas_height,
                                       bg='#303030',
                                       highlightthickness=0)
        self.piano_canvas.pack()

        self._draw_keys()

    def _draw_keys(self):
        ww = self.WHITE_WIDTH
        wh = self.WHITE_HEIGHT
        bw = self.BLACK_WIDTH
        bh = self.BLACK_HEIGHT

        self.white_positions = {}

        for i, (fname, label) in enumerate(self.WHITE_KEYS):
            x = i * ww
            self.white_positions[fname] = x

            rect = self.piano_canvas.create_rectangle(
                x + 1, 1, x + ww - 1, wh - 1,
                fill='#fafafa', outline='#888888', width=1
            )
            text = self.piano_canvas.create_text(
                x + ww // 2, wh - 20,
                text=label, font=('Arial', 7), fill='#333333'
            )
            text2 = self.piano_canvas.create_text(
                x + ww // 2, wh - 8,
                text=fname, font=('Arial', 6), fill='#888888'
            )
            for item in (rect, text, text2):
                self.piano_canvas.tag_bind(item, '<Button-1>',
                                            lambda e, f=fname: self.play(f))
            self.buttons[fname] = {
                'rect': rect, 'text': text, 'text2': text2,
                'type': 'white', 'x': x
            }

        for fname, after_white, label in self.BLACK_KEYS:
            if after_white not in self.white_positions:
                continue
            x_white = self.white_positions[after_white]
            cx = x_white + ww
            x1 = cx - bw // 2
            y1 = 1
            x2 = cx + bw // 2
            y2 = bh

            rect = self.piano_canvas.create_rectangle(
                x1, y1, x2, y2,
                fill='#1a1a1a', outline='#000000', width=1
            )
            text = self.piano_canvas.create_text(
                cx, bh - 14,
                text=label, font=('Arial', 6), fill='#dddddd'
            )
            text2 = self.piano_canvas.create_text(
                cx, bh - 5,
                text=fname, font=('Arial', 5), fill='#aaaaaa'
            )
            for item in (rect, text, text2):
                self.piano_canvas.tag_bind(item, '<Button-1>',
                                            lambda e, f=fname: self.play(f))
            self.buttons[fname] = {
                'rect': rect, 'text': text, 'text2': text2,
                'type': 'black', 'x': x1
            }

    def toggle_sound(self):
        if not HAS_SOUND:
            return
        self.sound_enabled = not self.sound_enabled
        self.sound_btn.config(text=f"🔊 Звук: {'Вкл' if self.sound_enabled else 'Выкл'}")

    def play(self, fname):
        if not HAS_SOUND or not self.sound_enabled:
            self._flash(fname)
            return
        freq = FREQ.get(fname)
        if freq:
            def beep():
                try:
                    winsound.Beep(int(round(freq)), 400)
                except Exception:
                    pass
            threading.Thread(target=beep, daemon=True).start()
        self._flash(fname)

    def _flash(self, fname):
        info = self.buttons.get(fname)
        if not info:
            return
        rect = info['rect']
        old_fill = self.piano_canvas.itemcget(rect, 'fill')
        self.piano_canvas.itemconfig(rect, fill='#a0d0ff')

        def restore():
            self.piano_canvas.itemconfig(rect, fill=old_fill)

        self.after(180, restore)


# ==================== ГЛАВНОЕ ПРИЛОЖЕНИЕ ====================

class NoteTrainerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Тренажёр нот, длительностей и интервалов")

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        win_w = min(980, sw - 40)
        win_h = min(900, sh - 80)
        x = max(0, (sw - win_w) // 2)
        y = max(0, (sh - win_h) // 2 - 10)
        self.root.geometry(f"{win_w}x{win_h}+{x}+{y}")
        self.root.resizable(True, True)

        self.hint_label = tk.Label(
            self.root,
            text="Нажмите в любое место экрана для продолжения",
            font=('Arial', 9, 'italic'),
            fg='#666666',
            bg='#f0f0f0'
        )
        self.hint_label.pack(side='bottom', fill='x', pady=(0, 2))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=(5, 0))

        self.trainer_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.trainer_tab, text="  Тренажёр  ")

        self.piano_tab = PianoTab(self.notebook)
        self.notebook.add(self.piano_tab, text="  Пианино  ")

        self.section = tk.StringVar(value='notes')
        self.mode = tk.StringVar(value='free')
        self.race_length = tk.IntVar(value=10)
        self.with_accidentals = tk.BooleanVar(value=False)

        self.score = 0
        self.total = 0
        self.current_note = None
        self.current_duration = None
        self.current_interval = None
        self.awaiting_answer = False
        self.waiting_next = False
        self.sound_enabled = HAS_SOUND
        self.last_selected_note = None

        self.race_active = False
        self.race_notes_left = 0
        self.race_start_time = 0
        self.race_times = []
        self.note_start_time = 0

        self.records = {
            'notes': None,
            'durations': None,
            'intervals': None,
        }

        self._restart_job = None

        self.build_trainer_ui()
        self.on_section_change()

    def build_trainer_ui(self):
        parent = self.trainer_tab

        sec_frame = ttk.LabelFrame(parent, text="Раздел", padding=6)
        sec_frame.pack(fill='x', padx=10, pady=3)

        ttk.Radiobutton(sec_frame, text="Ноты",
                        variable=self.section, value='notes',
                        command=self.on_section_change).pack(side='left', padx=6)
        ttk.Radiobutton(sec_frame, text="Длительности",
                        variable=self.section, value='durations',
                        command=self.on_section_change).pack(side='left', padx=6)
        ttk.Radiobutton(sec_frame, text="Интервалы",
                        variable=self.section, value='intervals',
                        command=self.on_section_change).pack(side='left', padx=6)

        mode_frame = ttk.LabelFrame(parent, text="Режим", padding=6)
        mode_frame.pack(fill='x', padx=10, pady=3)

        ttk.Radiobutton(mode_frame, text="Свободный",
                        variable=self.mode, value='free',
                        command=self.on_mode_change).pack(side='left', padx=6)
        ttk.Radiobutton(mode_frame, text="Забег",
                        variable=self.mode, value='race',
                        command=self.on_mode_change).pack(side='left', padx=6)

        self.race_spin = ttk.Spinbox(mode_frame, from_=10, to=30, increment=5,
                                      textvariable=self.race_length, width=4,
                                      command=self.on_mode_change)
        self.race_spin.pack(side='left', padx=2)
        self.race_unit_label = ttk.Label(mode_frame, text="нот")
        self.race_unit_label.pack(side='left')

        ttk.Separator(mode_frame, orient='vertical').pack(side='left', fill='y', padx=8)
        self.acc_check = ttk.Checkbutton(mode_frame,
                                          text="Диезы и бемоли",
                                          variable=self.with_accidentals,
                                          command=self.on_mode_change)
        self.acc_check.pack(side='left', padx=4)

        info = ttk.Frame(parent, padding=2)
        info.pack(fill='x', padx=10)
        self.info_label = ttk.Label(info, text="", font=('Arial', 10))
        self.info_label.pack(side='left')

        self.record_label = ttk.Label(info, text="", font=('Arial', 10, 'italic'),
                                       foreground='#006600')
        self.record_label.pack(side='right')

        self.canvas = NoteCanvas(parent, width=700, height=180)
        self.canvas.pack(pady=2)

        self.answer_frame = ttk.LabelFrame(parent, text="Ответ", padding=6)
        self.answer_frame.pack(fill='x', padx=10, pady=2)

        self.note_buttons = BigChoiceButtonsTwoRows(
            self.answer_frame,
            list(NOTE_NAMES_RU.values()),
            self.on_choice, font_size=18, btn_width=10, rows=2
        )

        self.dur_buttons = BigChoiceButtonsTwoRows(
            self.answer_frame,
            [d[0] for d in DURATIONS],
            self.on_choice, font_size=18, btn_width=12, rows=2
        )

        self.interval_buttons = BigChoiceButtonsTwoRows(
            self.answer_frame,
            [i[0] for i in INTERVALS],
            self.on_choice, font_size=15, btn_width=8, rows=3
        )

        self.acc_row = ttk.Frame(self.answer_frame)
        self.acc_buttons = BigChoiceButtons(
            self.acc_row,
            ['Без знака', '♯ Диез', '♭ Бемоль'],
            self.on_accidental,
            font_size=15, btn_width=11
        )

        fb_frame = ttk.Frame(self.answer_frame)
        fb_frame.pack(fill='x', pady=(4, 0))

        self.feedback_label = ttk.Label(fb_frame, text="",
                                         font=('Arial', 12, 'bold'))
        self.feedback_label.pack(side='left')

        self.replay_btn = tk.Button(fb_frame, text="🔊 Ещё раз",
                                     command=self.replay_sound,
                                     font=('Arial', 11, 'bold'),
                                     width=11, height=1,
                                     state='disabled',
                                     bg='#fff0c0', activebackground='#ffe090',
                                     relief='raised', bd=2)
        self.replay_btn.pack(side='right', padx=5)

        stat_frame = ttk.Frame(parent, padding=2)
        stat_frame.pack(fill='x', padx=10, pady=(0, 0))
        self.stat_label = ttk.Label(stat_frame, text="Правильно: 0 / 0",
                                     font=('Arial', 10))
        self.stat_label.pack(side='left')

        if HAS_SOUND:
            self.sound_btn = tk.Button(stat_frame, text="🔊 Звук: Вкл",
                                        font=('Arial', 9),
                                        command=self.toggle_sound)
            self.sound_btn.pack(side='right', padx=5)

        ttk.Button(stat_frame, text="Сброс статистики",
                   command=self.reset_stats).pack(side='right', padx=5)

        self._bind_global_click()
        self.root.bind('<Return>', lambda e: self.on_enter())

    def _bind_global_click(self):
        self.trainer_tab.bind('<Button-1>', self._on_global_click, add='+')

        def bind_recursive(widget):
            for child in widget.winfo_children():
                if isinstance(child, (tk.Button, ttk.Button, ttk.Combobox,
                                       ttk.Spinbox, ttk.Radiobutton,
                                       ttk.Checkbutton)):
                    pass
                else:
                    child.bind('<Button-1>', self._on_global_click, add='+')
                bind_recursive(child)
        bind_recursive(self.trainer_tab)

    def _on_global_click(self, event):
        if not self.waiting_next:
            return
        if self._restart_job is not None:
            return
        self.go_next()

    def on_enter(self):
        if self.waiting_next and self._restart_job is None:
            self.go_next()

    def toggle_sound(self):
        if not HAS_SOUND:
            return
        self.sound_enabled = not self.sound_enabled
        self.sound_btn.config(text=f"🔊 Звук: {'Вкл' if self.sound_enabled else 'Выкл'}")

    # ---------- Переключения ----------

    def on_section_change(self):
        sec = self.section.get()

        self.note_buttons.pack_forget()
        self.dur_buttons.pack_forget()
        self.interval_buttons.pack_forget()
        self.acc_row.pack_forget()

        units = {'notes': 'нот', 'durations': 'длительностей', 'intervals': 'интервалов'}
        self.race_unit_label.config(text=units.get(sec, 'нот'))

        if sec == 'notes':
            self.note_buttons.pack(fill='x', pady=2)
            if self.with_accidentals.get():
                self.acc_row.pack(fill='x', pady=2)
                self.acc_buttons.pack(fill='x')
        elif sec == 'durations':
            self.dur_buttons.pack(fill='x', pady=2)
        else:
            self.interval_buttons.pack(fill='x', pady=2)

        self.reset_all()
        if self.mode.get() == 'race':
            self._start_race_again()
        else:
            self.next_note()

    def on_mode_change(self):
        sec = self.section.get()
        self.acc_row.pack_forget()
        if sec == 'notes' and self.with_accidentals.get():
            self.acc_row.pack(fill='x', pady=2)
            self.acc_buttons.pack(fill='x')
        self.reset_all()
        if self.mode.get() == 'race':
            self._start_race_again()
        else:
            self.next_note()

    def reset_all(self):
        self._restart_job = None
        self.race_active = False
        self.race_notes_left = 0
        self.race_times = []
        self.score = 0
        self.total = 0
        self.waiting_next = False
        self.replay_btn.config(state='disabled')
        self.note_buttons.reset_colors()
        self.dur_buttons.reset_colors()
        self.interval_buttons.reset_colors()
        self.acc_buttons.reset_colors()
        self.note_buttons.set_enabled(True)
        self.dur_buttons.set_enabled(True)
        self.interval_buttons.set_enabled(True)
        self.acc_buttons.set_enabled(True)
        self.update_stats()
        self.info_label.config(text="")
        self.update_record_label()

    def reset_stats(self):
        self._restart_job = None
        self.score = 0
        self.total = 0
        self.race_active = False
        self.race_notes_left = 0
        self.race_times = []
        self.waiting_next = False
        self.replay_btn.config(state='disabled')
        self.update_stats()
        self.info_label.config(text="")
        if self.mode.get() == 'race':
            self._start_race_again()
        else:
            self.next_note()

    def update_stats(self):
        self.stat_label.config(text=f"Правильно: {self.score} / {self.total}")

    def update_record_label(self):
        sec = self.section.get()
        rec = self.records.get(sec)
        if rec is not None:
            self.record_label.config(text=f"🏆 Рекорд: {rec:.2f} с/задание")
        else:
            self.record_label.config(text="")

    # ---------- Звук ----------

    def get_freq(self, note):
        letter, octave, offset, acc = note
        base_freq = FREQ.get(f"{letter}{octave}")
        if not base_freq:
            return None
        if acc == 'sharp':
            return base_freq * (2 ** (1 / 12))
        if acc == 'flat':
            return base_freq / (2 ** (1 / 12))
        return base_freq

    def _beep(self, freq, duration_sec):
        if not HAS_SOUND or not self.sound_enabled:
            return
        def run():
            try:
                winsound.Beep(int(round(freq)), int(duration_sec * 1000))
            except Exception:
                pass
        threading.Thread(target=run, daemon=True).start()

    def play_note_sound(self, note, duration_sec=0.4):
        freq = self.get_freq(note)
        if freq:
            self._beep(freq, duration_sec)

    def play_interval(self, lower, upper, duration_sec=0.4):
        if not HAS_SOUND or not self.sound_enabled:
            return
        f_l = self.get_freq(lower)
        f_u = self.get_freq(upper)
        if not f_l or not f_u:
            return
        def run():
            try:
                winsound.Beep(int(round(f_l)), int(duration_sec * 1000))
                winsound.Beep(int(round(f_u)), int(duration_sec * 1000))
            except Exception:
                pass
        threading.Thread(target=run, daemon=True).start()

    def replay_sound(self):
        sec = self.section.get()
        if sec == 'notes' and self.current_note:
            self.play_note_sound(self.current_note, 0.4)
        elif sec == 'durations' and self.current_note:
            dur_type = self.current_duration[2]
            dur_map = {'whole': 1.6, 'half': 0.9, 'quarter': 0.5, 'eighth': 0.25}
            self.play_note_sound(self.current_note, dur_map.get(dur_type, 0.5))
        elif sec == 'intervals' and self.current_interval:
            self.play_interval(self.current_interval[0],
                                self.current_interval[1], 0.4)

    # ---------- Логика тренажёра ----------

    def _start_race_again(self):
        """Явный старт нового забега."""
        self._restart_job = None
        self.race_active = True
        self.race_notes_left = self.race_length.get()
        self.race_times = []
        self.race_start_time = time.time()
        self.score = 0
        self.total = 0
        self.update_stats()
        self.info_label.config(text="")
        self.next_note()

    def _restart_race_after_error(self):
        """Перезапуск забега после ошибки."""
        self._restart_job = None
        self.waiting_next = False
        self.replay_btn.config(state='disabled')
        self.race_active = False
        self.race_notes_left = 0
        self.race_times = []
        self.score = 0
        self.total = 0
        self.update_stats()
        self.info_label.config(text="Забег перезапущен из-за ошибки!")
        self.root.after(500, self._start_race_again)

    def next_note(self):
        sec = self.section.get()

        if self.mode.get() == 'race' and self.race_notes_left <= 0:
            self.finish_race()
            return

        self.feedback_label.config(text="")
        self.awaiting_answer = True
        self.waiting_next = False
        self.replay_btn.config(state='disabled')
        self.last_selected_note = None

        for bb in (self.note_buttons, self.dur_buttons,
                    self.interval_buttons, self.acc_buttons):
            bb.reset_colors()
            bb.set_enabled(True)

        self.note_start_time = time.time()
        use_acc = self.with_accidentals.get()
        pool = TREBLE_NOTES_ACC if use_acc else TREBLE_NOTES

        if sec == 'durations':
            note = choose_note(pool, use_acc)
            dur = random.choice(DURATIONS)
            self.current_note = note
            self.current_duration = dur
            self.current_interval = None
            self.canvas.show_new_duration(note, dur)
        elif sec == 'intervals':
            examples = build_interval_examples(pool, max_top_octave=6)
            if not examples:
                self.current_interval = None
                return
            lower, upper, iname = choose_interval_example(examples)
            self.current_interval = (lower, upper, iname)
            self.current_note = None
            self.current_duration = None
            self.canvas.show_new_interval((lower, upper))
        else:
            note = choose_note(pool, use_acc)
            self.current_note = note
            self.current_duration = None
            self.current_interval = None
            self.canvas.show_new_note(note, None)

        if self.mode.get() == 'race':
            units = {'notes': 'нот', 'durations': 'длительностей',
                     'intervals': 'интервалов'}
            self.info_label.config(
                text=f"Забег: осталось {self.race_notes_left} {units.get(sec, 'нот')}"
            )

    def finish_answer(self, correct, correct_text):
        self.total += 1
        elapsed = time.time() - self.note_start_time

        if self.mode.get() == 'race' and self.race_active:
            self.race_times.append(elapsed)
            self.race_notes_left -= 1

        self.awaiting_answer = False
        self.note_buttons.set_enabled(False)
        self.dur_buttons.set_enabled(False)
        self.interval_buttons.set_enabled(False)
        self.acc_buttons.set_enabled(False)

        if correct:
            self.score += 1
            self.feedback_label.config(text="✓ Верно!", foreground='green')
        else:
            self.feedback_label.config(
                text=f"✗ Неверно. Правильно: {correct_text}",
                foreground='red'
            )

        self.update_stats()
        self.replay_sound()

        if self.mode.get() == 'race' and self.race_active and not correct:
            self.waiting_next = True
            self.replay_btn.config(state='normal')
            self._restart_job = self.root.after(1200, self._restart_race_after_error)
            return

        self.waiting_next = True
        self.replay_btn.config(state='normal')

    def on_choice(self, chosen_text):
        if not self.awaiting_answer:
            return

        sec = self.section.get()

        if sec == 'notes':
            self.last_selected_note = chosen_text
            if self.with_accidentals.get():
                return
            letter, octave, offset, acc = self.current_note
            correct_note = NOTE_NAMES_RU[letter]
            correct = (chosen_text == correct_note)
            self.finish_answer(correct, correct_note)
        elif sec == 'durations':
            correct = (chosen_text == self.current_duration[0])
            self.finish_answer(correct, self.current_duration[0])
        else:
            correct = (chosen_text == self.current_interval[2])
            self.finish_answer(correct, self.current_interval[2])

    def on_accidental(self, chosen_acc):
        if not self.awaiting_answer or self.section.get() != 'notes':
            return
        if self.last_selected_note is None:
            return

        letter, octave, offset, acc = self.current_note
        correct_note = NOTE_NAMES_RU[letter]

        if chosen_acc == 'Без знака':
            chosen_key = None
        elif chosen_acc == '♯ Диез':
            chosen_key = 'sharp'
        else:
            chosen_key = 'flat'

        correct = (self.last_selected_note == correct_note) and (chosen_key == acc)

        if acc is None:
            correct_text = correct_note
        elif acc == 'sharp':
            correct_text = f"{correct_note}♯"
        else:
            correct_text = f"{correct_note}♭"

        if not correct:
            if acc is None:
                self.acc_buttons.flash_correct('Без знака')
            elif acc == 'sharp':
                self.acc_buttons.flash_correct('♯ Диез')
            else:
                self.acc_buttons.flash_correct('♭ Бемоль')

        self.finish_answer(correct, correct_text)

    def go_next(self):
        if not self.waiting_next:
            return
        if self._restart_job is not None:
            return
        self.waiting_next = False
        self.replay_btn.config(state='disabled')
        if self.mode.get() == 'race' and self.race_notes_left <= 0:
            self.finish_race()
        else:
            self.next_note()

    def finish_race(self):
        self.race_active = False
        self.awaiting_answer = False
        self.waiting_next = False
        self.replay_btn.config(state='disabled')
        total_time = time.time() - self.race_start_time
        avg = (sum(self.race_times) / len(self.race_times)) if self.race_times else 0
        best = min(self.race_times) if self.race_times else 0

        sec = self.section.get()
        old_record = self.records.get(sec)
        new_record = False
        if avg > 0:
            if old_record is None or avg < old_record:
                self.records[sec] = avg
                new_record = True

        self.update_record_label()

        units = {'notes': 'нот', 'durations': 'длительностей',
                 'intervals': 'интервалов'}
        unit = units.get(sec, 'нот')

        record_note = ""
        if new_record:
            record_note = " 🏆 НОВЫЙ РЕКОРД!"
        elif old_record is not None:
            record_note = f" (рекорд: {old_record:.2f})"

        self.info_label.config(
            text=f"🏁 Забег! Время: {total_time:.1f} с | "
                 f"Среднее: {avg:.2f} с/{unit} | Лучшее: {best:.2f} с | "
                 f"Счёт: {self.score}/{self.total}{record_note}"
        )
        self.canvas.clear()
        self.root.after(200, lambda: self._ask_restart(total_time, avg,
                                                        new_record, old_record))

    def _ask_restart(self, total_time, avg, new_record, old_record):
        sec = self.section.get()
        msg = (f"Общее время: {total_time:.1f} сек\n"
               f"Среднее время на 1 задание: {avg:.2f} сек\n"
               f"Правильно: {self.score}/{self.total}\n")
        if new_record:
            if old_record is not None:
                msg += f"\n🏆 НОВЫЙ РЕКОРД! (было: {old_record:.2f})\n"
            else:
                msg += "\n🏆 ПЕРВЫЙ РЕКОРД!\n"
        elif old_record is not None:
            msg += f"\n🏆 Рекорд: {old_record:.2f} сек\n"
        msg += "\nНачать новый забег?"

        if messagebox.askyesno("Забег завершён", msg):
            self.reset_stats()


# ==================== ЗАПУСК ====================

if __name__ == '__main__':
    root = tk.Tk()
    app = NoteTrainerApp(root)
    root.mainloop()