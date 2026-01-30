import tkinter as tk
from tkinter import ttk
from pygame import mixer
from deepface import DeepFace
import cv2
import os

# =========================
# INITIAL SETUP
# =========================

mixer.init()

# --- Emotion to folder mapping ---
emotion_to_folder = {
    "happy": "songs/happy",
    "sad": "songs/sad",
    "angry": "songs/angry",
    "neutral": "songs/neutral",
    "disgust": "songs/disgust",
    "excited": "songs/excited"
}

# --- Globals ---
current_emotion = None
playlist = []
current_index = 0
is_paused = False
is_dark_theme = True

# --- Fonts ---
FONT_TITLE = ("Segoe UI", 24, "bold")
FONT_H2 = ("Segoe UI", 16, "bold")
FONT_LABEL = ("Segoe UI", 11)
FONT_BUTTON = ("Segoe UI", 11, "bold")
FONT_SMALL = ("Segoe UI", 9)

# --- Emotion UI ---
EMOTION_UI = {
    "happy": {"emoji": "😄", "color": "#FFD700"},
    "sad": {"emoji": "😢", "color": "#1E90FF"},
    "angry": {"emoji": "😡", "color": "#FF4500"},
    "neutral": {"emoji": "😐", "color": "#B0C4DE"},
    "disgust": {"emoji": "🤢", "color": "#556B2F"},
    "excited": {"emoji": "🤩", "color": "#FF69B4"}
}

# --- Themes ---
themes = {
    "dark": {
        "bg": "#181A20",
        "surface": "#20232A",
        "surface2": "#242731",
        "fg": "#FFFFFF",
        "muted": "#B8C1CC",
        "accent": "#00D4FF",
        "accent2": "#7C4DFF",
        "header_bg": "#111318",
        "footer_bg": "#111318",
        "card_border": "#2D313B",
        "progress": "#00D4FF"
    },
    "light": {
        "bg": "#F6F7FB",
        "surface": "#FFFFFF",
        "surface2": "#F0F2F7",
        "fg": "#15171A",
        "muted": "#5B6673",
        "accent": "#1E88E5",
        "accent2": "#8E24AA",
        "header_bg": "#FFFFFF",
        "footer_bg": "#FFFFFF",
        "card_border": "#E5E7EB",
        "progress": "#1E88E5"
    }
}

def get_theme():
    return themes["dark"] if is_dark_theme else themes["light"]

# =========================
# MAIN WINDOW
# =========================

root = tk.Tk()
root.title("Emotion-Aware Music Player")
root.geometry("980x680")
root.minsize(900, 600)
root.resizable(True, True)

# Gradient canvas background
bg_canvas = tk.Canvas(root, highlightthickness=0)
bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

# =========================
# STYLING
# =========================

style = ttk.Style()
style.theme_use("clam")

def style_buttons():
    th = get_theme()
    style.configure(
        "Primary.TButton",
        font=FONT_BUTTON,
        foreground=th["fg"],
        background=th["accent"],
        padding=(14, 10),
        borderwidth=0
    )
    style.map("Primary.TButton", background=[("active", th["accent2"]), ("pressed", th["accent2"])])

    style.configure(
        "Secondary.TButton",
        font=FONT_BUTTON,
        foreground=th["fg"],
        background=th["surface2"],
        padding=(12, 9),
        borderwidth=0
    )
    style.map("Secondary.TButton", background=[("active", th["surface"]), ("pressed", th["surface"])])

    style.configure(
        "Icon.TButton",
        font=("Segoe UI Emoji", 13),
        foreground=th["fg"],
        background=th["surface2"],
        padding=(10, 8),
        borderwidth=0
    )
    style.map("Icon.TButton", background=[("active", th["surface"]), ("pressed", th["surface"])])

    style.configure("TProgressbar", troughcolor=th["surface2"], background=th["progress"])

# =========================
# HEADER
# =========================

header = tk.Frame(root, bd=0)
header.pack(side="top", fill="x")

title_wrap = tk.Frame(header)
title_wrap.pack(fill="x", padx=24, pady=(18, 10))

title_label = tk.Label(title_wrap, text="Emotion-Aware Music Player", font=FONT_TITLE)
subtitle_label = tk.Label(title_wrap, text="Let your mood pick the music. Detect emotion, auto-curate, and vibe.", font=FONT_LABEL)

title_label.pack(anchor="w")
subtitle_label.pack(anchor="w", pady=(6, 0))

# =========================
# BODY LAYOUT
# =========================

body = tk.Frame(root)
body.pack(fill="both", expand=True, padx=24, pady=12)

left_col = tk.Frame(body, bd=0)
right_col = tk.Frame(body, bd=0)
left_col.pack(side="left", fill="both", expand=True, padx=(0, 12))
right_col.pack(side="left", fill="both", expand=True, padx=(12, 0))

# --- Helper to create cards
def make_card(parent, title_text):
    th = get_theme()
    card = tk.Frame(parent, bd=0, highlightthickness=1, highlightbackground=th["card_border"])
    header = tk.Label(card, text=title_text, font=FONT_H2)
    divider = tk.Frame(card, height=1, bd=0, bg=th["card_border"])
    header.pack(anchor="w", padx=16, pady=(14, 10))
    divider.pack(fill="x", padx=16)
    return card

# =========================
# CONTROLS CARD
# =========================

controls_card = make_card(left_col, "Controls")
controls_card.pack(fill="x", pady=(0, 16))

controls_inner = tk.Frame(controls_card, bd=0)
controls_inner.pack(fill="x", padx=16, pady=14)

song_label = tk.Label(controls_inner, text="Click Start to detect emotion and play music.", font=FONT_LABEL)
song_label.pack(anchor="w")

# Emoji + description for detected emotion
emotion_emoji_lbl = tk.Label(controls_inner, text="😐", font=("Segoe UI Emoji", 40))
emotion_emoji_lbl.pack(anchor="w", pady=(10, 0))

emotion_desc_lbl = tk.Label(controls_inner, text="Emotion: Neutral", font=FONT_LABEL)
emotion_desc_lbl.pack(anchor="w", pady=(2, 0))

# Transport buttons
transport = tk.Frame(controls_inner)
transport.pack(fill="x", pady=(12, 8))

btn_prev = ttk.Button(transport, text="⏮", style="Icon.TButton", command=lambda: previous_song())
btn_pp   = ttk.Button(transport, text="⏯", style="Icon.TButton", command=lambda: play_pause())
btn_next = ttk.Button(transport, text="⏭", style="Icon.TButton", command=lambda: next_song())

btn_prev.pack(side="left", padx=(0, 6))
btn_pp.pack(side="left", padx=6)
btn_next.pack(side="left", padx=6)

# Actions row
actions = tk.Frame(controls_inner)
actions.pack(fill="x", pady=(8, 8))

btn_start  = ttk.Button(actions, text="▶ Start", style="Primary.TButton", command=lambda: start_music())
btn_stop   = ttk.Button(actions, text="⏹ Stop", style="Secondary.TButton", command=lambda: stop_music())
btn_theme  = ttk.Button(actions, text="🌗 Toggle theme", style="Secondary.TButton", command=lambda: toggle_theme())
btn_exit   = ttk.Button(actions, text="⎋ Exit", style="Secondary.TButton", command=lambda: exit_app())

btn_start.pack(side="left", padx=(0, 8))
btn_stop.pack(side="left", padx=8)
btn_theme.pack(side="left", padx=8)
btn_exit.pack(side="left", padx=8)

# Progress bar + time
music_frame = tk.Frame(controls_inner)
music_frame.pack(fill="x", pady=(12, 0))

progress = ttk.Progressbar(music_frame, orient="horizontal", mode="determinate", length=520)
progress.pack(fill="x")

time_label = tk.Label(music_frame, text="00:00     00:00", font=FONT_SMALL)
time_label.pack(anchor="e", pady=(6, 0))

# Volume
volume_row = tk.Frame(controls_inner)
volume_row.pack(fill="x", pady=(12, 0))

vol_label = tk.Label(volume_row, text="Volume", font=FONT_LABEL)
vol_label.pack(side="left")

volume_slider = ttk.Scale(volume_row, from_=0, to=100, orient="horizontal", command=lambda v: set_volume(v), length=180)
volume_slider.set(70)
volume_slider.pack(side="left", padx=(14, 0))

# =========================
# PLAYLIST CARD
# =========================

playlist_card = make_card(right_col, "Playlist")
playlist_card.pack(fill="both", expand=True)

playlist_inner = tk.Frame(playlist_card, bd=0)
playlist_inner.pack(fill="both", expand=True, padx=16, pady=14)

playlist_list = tk.Listbox(playlist_inner, height=14, activestyle="dotbox")
playlist_list.pack(fill="both", expand=True)

# Double-click handler
def on_playlist_double_click(event):
    global current_index
    sel = playlist_list.curselection()
    if sel:
        current_index = sel[0]
        play_song()
playlist_list.bind("<Double-Button-1>", on_playlist_double_click)

# =========================
# NOW PLAYING CARD
# =========================

info_card = make_card(right_col, "Now Playing")
info_card.pack(fill="x", pady=(16, 0))

info_inner = tk.Frame(info_card, bd=0)
info_inner.pack(fill="x", padx=16, pady=14)

now_playing = tk.Label(info_inner, text="No track loaded.", font=FONT_LABEL)
now_playing.pack(anchor="w")

# =========================
# FOOTER
# =========================

footer = tk.Frame(root, bd=0)
footer.pack(side="bottom", fill="x")

footer_inner = tk.Frame(footer)
footer_inner.pack(fill="x", padx=24, pady=10)

foot_left = tk.Label(footer_inner, text="Made with ❤️ by Ritesh", font=FONT_SMALL)
foot_right = tk.Label(footer_inner, text="DeepFace • OpenCV • Pygame", font=FONT_SMALL)
foot_left.pack(side="left")
foot_right.pack(side="right")

# =========================
# THEME HANDLING
# =========================

def update_theme():
    th = get_theme()

    root.configure(bg=th["bg"])
    header.configure(bg=th["header_bg"])
    title_wrap.configure(bg=th["header_bg"])
    title_label.configure(bg=th["header_bg"], fg=th["fg"])
    subtitle_label.configure(bg=th["header_bg"], fg=th["muted"])

    body.configure(bg=th["bg"])
    left_col.configure(bg=th["bg"])
    right_col.configure(bg=th["bg"])

    for card in [controls_card, playlist_card, info_card]:
        card.configure(bg=th["surface"], highlightbackground=th["card_border"])

    for lbl in [song_label, emotion_desc_lbl, time_label, vol_label, now_playing]:
        lbl.configure(bg=th["surface"], fg=th["fg"])

    for f in [controls_inner, music_frame, transport, actions, volume_row, playlist_inner, info_inner]:
        f.configure(bg=th["surface"])

    playlist_list.configure(bg=th["surface2"], fg=th["fg"], selectbackground=th["accent"], highlightthickness=0)

    footer.configure(bg=th["footer_bg"])
    footer_inner.configure(bg=th["footer_bg"])
    foot_left.configure(bg=th["footer_bg"], fg=th["muted"])
    foot_right.configure(bg=th["footer_bg"], fg=th["muted"])

    style_buttons()
    draw_gradient()

def toggle_theme():
    global is_dark_theme
    is_dark_theme = not is_dark_theme
    update_theme()

# =========================
# MUSIC FUNCTIONS
# =========================

def format_time(ms):
    secs = int(max(ms, 0)/1000)
    return f"{secs//60:02d}:{secs%60:02d}"

def update_emotion_ui(emotion):
    info = EMOTION_UI.get(emotion, EMOTION_UI["neutral"])
    emotion_emoji_lbl.config(text=info["emoji"])
    emotion_desc_lbl.config(text=f"Emotion: {emotion.capitalize()}")

def detect_emotion():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        song_label.config(text="Webcam not accessible.")
        return "neutral"

    for _ in range(20):
        ret, frame = cap.read()
        if ret:
            cv2.imshow("Look at the camera…", frame)
            cv2.waitKey(40)

    ret, frame = cap.read()
    cap.release()
    cv2.destroyAllWindows()
    if not ret:
        return "neutral"

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")\
        .detectMultiScale(gray, 1.3, 5)

    if len(faces) == 0:
        return "neutral"

    x, y, w, h = faces[0]
    face_img = frame[y:y+h, x:x+w]
    cv2.imwrite("face.jpg", face_img)

    try:
        result = DeepFace.analyze(img_path="face.jpg", actions=['emotion'], enforce_detection=False)
        emotion = result[0]['dominant_emotion']
        return emotion if emotion in emotion_to_folder else "neutral"
    except:
        return "neutral"

def load_playlist_for_emotion(emotion):
    global playlist, current_index
    folder = emotion_to_folder.get(emotion)
    if not folder or not os.path.exists(folder):
        song_label.config(text=f"No folder for emotion: {emotion}")
        playlist = []
        refresh_playlist_view()
        return False

    songs = [f for f in os.listdir(folder) if f.lower().endswith(".mp3")]
    songs.sort()
    if not songs:
        song_label.config(text=f"No songs in folder: {emotion}")
        playlist = []
        refresh_playlist_view()
        return False

    playlist = songs
    current_index = 0
    refresh_playlist_view()
    return True

def refresh_playlist_view():
    playlist_list.delete(0, tk.END)
    for i, item in enumerate(playlist):
        mark = "➤ " if i == current_index else "   "
        playlist_list.insert(tk.END, f"{mark}{item}")

def play_song():
    global is_paused, current_emotion
    if not playlist:
        return
    is_paused = False
    folder = emotion_to_folder[current_emotion]
    song = os.path.join(folder, playlist[current_index])
    try:
        mixer.music.load(song)
        mixer.music.play()
        song_label.config(text=f"Now Playing: {os.path.basename(song)}")
        now_playing.config(text=f"{current_emotion.capitalize()} • {os.path.basename(song)}")
        refresh_playlist_view()
    except Exception as e:
        song_label.config(text=f"Error playing song: {e}")

def start_music():
    global current_emotion
    song_label.config(text="Detecting emotion…")
    root.update_idletasks()
    emotion = detect_emotion()
    current_emotion = emotion
    update_emotion_ui(emotion)
    ok = load_playlist_for_emotion(emotion)
    if not ok:
        return
    play_song()

def stop_music():
    mixer.music.stop()
    song_label.config(text="Music stopped.")
    now_playing.config(text="No track loaded.")
    progress.stop()

def play_pause():
    global is_paused
    if mixer.music.get_busy() and not is_paused:
        mixer.music.pause()
        is_paused = True
        song_label.config(text="Paused.")
    else:
        try:
            mixer.music.unpause()
            is_paused = False
            song_label.config(text="Resumed.")
        except:
            if playlist:
                play_song()

def next_song():
    global current_index
    if playlist:
        current_index = (current_index + 1) % len(playlist)
        play_song()

def previous_song():
    global current_index
    if playlist:
        current_index = (current_index - 1) % len(playlist)
        play_song()

def set_volume(val):
    mixer.music.set_volume(float(val)/100)

def exit_app():
    mixer.music.stop()
    root.destroy()

def tick():
    pos = mixer.music.get_pos()
    time_label.config(text=f"{format_time(pos)}  —  --:--")
    root.after(500, tick)

tick()

# =========================
# BACKGROUND GRADIENT
# =========================

def draw_gradient():
    bg_canvas.delete("all")
    w, h = root.winfo_width(), root.winfo_height()
    r1, g1, b1 = (18,18,22)
    r2, g2, b2 = (32,32,42)
    steps = 60
    for i in range(steps):
        r = int(r1 + (r2-r1)*i/steps)
        g = int(g1 + (g2-g1)*i/steps)
        b = int(b1 + (b2-b1)*i/steps)
        color = f"#{r:02x}{g:02x}{b:02x}"
        y1 = int(h*i/steps)
        y2 = int(h*(i+1)/steps)
        bg_canvas.create_rectangle(0,y1,w,y2,fill=color,outline="")

def on_resize(event):
    draw_gradient()
root.bind("<Configure>", on_resize)
draw_gradient()

update_theme()

root.mainloop()
