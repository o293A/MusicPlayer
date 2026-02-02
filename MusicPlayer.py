import os
import random
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pygame
import keyboard
from threading import Thread
import time

try:
    from mutagen.mp3 import MP3
    from mutagen.flac import FLAC
    from mutagen.oggvorbis import OggVorbis
    from mutagen.wave import WAVE
    MUTAGEN_AVAILABLE = True
except ImportError:
    MUTAGEN_AVAILABLE = False
    print("Mutagen not installed - music duration not available")

pygame.init()
pygame.mixer.init()

# Define custom event for music end
MUSIC_END_EVENT = pygame.USEREVENT + 1
pygame.mixer.music.set_endevent(MUSIC_END_EVENT)

# Supported audio extensions
AUDIO_EXTENSIONS = ('.mp3', '.wav', '.ogg', '.flac')

# Global variables
musics = []
current_index = 0
random_mode = False
played_tracks = set()
volume = 0.5
selected_folder = ""
running = True
player_window = None

# Time tracking variables
current_position = 0
music_start_time = 0
paused_time = 0
is_paused = False
current_duration = 0
status_indicator = None

# Variables to remember window geometry
window_geometry_before_pause = None
window_was_paused = False
window_stacking_order = None

# Select folder on first launch
def ask_for_music_folder():
    folder = filedialog.askdirectory(title="Choose parent music folder")
    if not folder:
        messagebox.showerror("Error", "No folder selected")
        return None
    return folder

# Load music files from selected folder
def load_music_files(folder):
    global musics
    musics = [f for f in os.listdir(folder) if f.lower().endswith(AUDIO_EXTENSIONS)]
    musics.sort()
    if not musics:
        messagebox.showwarning("Warning", "No music found in this folder.")
        return False
    return True

# Function to get audio file duration
def get_music_duration(file_path):
    if not MUTAGEN_AVAILABLE:
        return 0
    try:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.mp3':
            audio = MP3(file_path)
        elif ext == '.flac':
            audio = FLAC(file_path)
        elif ext == '.ogg':
            audio = OggVorbis(file_path)
        elif ext == '.wav':
            audio = WAVE(file_path)
        else:
            return 0
        return audio.info.length
    except:
        return 0

# Update status indicator
def update_status_indicator(playing=True):
    global status_indicator
    if status_indicator:
        if playing:
            status_indicator.config(bg="#00ff00", fg="#00ff00")  # Green
        else:
            status_indicator.config(bg="#ff0000", fg="#ff0000")  # Red

# Play music
def play_music(index, start_pos=0):
    global current_index, current_position, music_start_time, paused_time, is_paused, current_duration
    
    if index < 0 or index >= len(musics):
        return
    
    current_index = index
    current_position = start_pos
    track_path = os.path.join(selected_folder, musics[index])
    
    try:
        # Get music duration
        current_duration = get_music_duration(track_path)
        
        pygame.mixer.music.load(track_path)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(start=start_pos)
        music_start_time = time.time()
        paused_time = 0
        is_paused = False
        title_var.set(f"🎵 {musics[index]}")
        update_status_indicator(True)
        
        # Update progress bar
        update_progress_bar()
    except Exception as e:
        messagebox.showerror("Error", f"Cannot play music: {str(e)}")
        # Skip to next on error
        if len(musics) > 1:
            next_track()

# Function to get current position
def get_current_position():
    global current_position, music_start_time, paused_time, is_paused
    if is_paused:
        return current_position
    else:
        return current_position + (time.time() - music_start_time - paused_time)

# Next / previous / random
def next_track():
    global current_index, played_tracks
    if not musics:
        return
    
    if random_mode:
        remaining = list(set(range(len(musics))) - played_tracks)
        if not remaining:
            played_tracks.clear()
            remaining = list(range(len(musics)))
        current_index = random.choice(remaining)
        played_tracks.add(current_index)
    else:
        current_index = (current_index + 1) % len(musics)
    play_music(current_index)

def previous_track():
    global current_index
    if not musics:
        return
    current_index = (current_index - 1) % len(musics)
    play_music(current_index)

# Improved pause with window management - NO FLICKERING
def toggle_pause():
    global is_paused, current_position, music_start_time, paused_time
    global window_geometry_before_pause, window_was_paused, player_window, window_stacking_order
    
    if pygame.mixer.music.get_busy() and not is_paused:
        # Pause - save geometry and expand
        pygame.mixer.music.pause()
        current_position = get_current_position()
        is_paused = True
        update_status_indicator(False)
        
        if player_window:
            # Save current geometry
            window_geometry_before_pause = player_window.geometry()
            
            # Save focus/stacking state before bringing to front
            window_stacking_order = not player_window.focus_displayof()
            
            # Extract current dimensions and position
            geom_parts = window_geometry_before_pause.split('+')
            size_parts = geom_parts[0].split('x')
            current_width = int(size_parts[0])
            x_pos = int(geom_parts[1]) if len(geom_parts) > 1 else 0
            y_pos = int(geom_parts[2]) if len(geom_parts) > 2 else 0
            
            # Increase only height
            new_height = 400  # Height to display all buttons
            player_window.geometry(f"{current_width}x{new_height}+{x_pos}+{y_pos}")
            
            # Bring to front WITHOUT triggering flicker
            player_window.lift()
            player_window.attributes('-topmost', True)
            player_window.attributes('-topmost', False)
            # DO NOT use focus_force() to avoid flickering
            player_window.update_idletasks()
    else:
        # Resume - restore original geometry
        pygame.mixer.music.unpause()
        music_start_time = time.time()
        paused_time = 0
        is_paused = False
        update_status_indicator(True)
        
        if player_window and window_geometry_before_pause:
            # Restore exact geometry from before pause
            player_window.geometry(window_geometry_before_pause)
            
            # Return window to original stack level (background)
            player_window.lower()
            
            # Remove focus from window to restore exactly as before
            player_window.update()

# Seek in track
def seek(seconds):
    global current_position, music_start_time, paused_time
    
    if current_duration == 0:
        return
    
    new_position = get_current_position() + seconds
    
    # Clamp position
    if new_position < 0:
        new_position = 0
    elif new_position > current_duration:
        new_position = current_duration - 1
    
    # Reload track at new position
    was_paused = is_paused
    play_music(current_index, new_position)
    
    if was_paused:
        pygame.mixer.music.pause()
        current_position = new_position
        music_start_time = time.time()
        paused_time = 0

# Volume control
def set_volume(val):
    global volume
    volume = float(val)
    pygame.mixer.music.set_volume(volume)

# Update progress bar
def update_progress_bar():
    if not running or not player_window:
        return
    
    try:
        if current_duration > 0:
            pos = get_current_position()
            percentage = (pos / current_duration) * 100
            progress_var.set(min(percentage, 100))
            
            # Format time
            current_min = int(pos // 60)
            current_sec = int(pos % 60)
            total_min = int(current_duration // 60)
            total_sec = int(current_duration % 60)
            time_var.set(f"{current_min:02d}:{current_sec:02d} / {total_min:02d}:{total_sec:02d}")
        
        player_window.after(100, update_progress_bar)
    except:
        pass

# Keyboard listener
def keyboard_listener():
    while running:
        try:
            if keyboard.is_pressed('²'):
                toggle_pause()
                time.sleep(0.3)
        except:
            pass
        time.sleep(0.05)

# Check for music end
def check_music_end():
    if not running:
        return
    
    for event in pygame.event.get():
        if event.type == MUSIC_END_EVENT:
            next_track()
    
    if player_window:
        player_window.after(100, check_music_end)

# Close application
def on_closing():
    global running
    running = False
    pygame.mixer.music.stop()
    pygame.quit()
    try:
        root.quit()
        root.destroy()
    except:
        pass
    exit()

# Function to change folder
def change_folder():
    global selected_folder
    new_folder = filedialog.askdirectory(title="Choose a new music folder")
    if new_folder:
        selected_folder = new_folder
        if load_music_files(selected_folder):
            pygame.mixer.music.stop()
            play_music(0)
            messagebox.showinfo("Success", f"Folder changed: {len(musics)} tracks found")
        else:
            messagebox.showwarning("Warning", "No music found in this folder")

# Function to click on progress bar
def on_progress_click(event):
    if current_duration > 0:
        # Calculate clicked position as percentage
        click_position = event.x / event.widget.winfo_width()
        new_time = click_position * current_duration
        
        # Go to that position
        seek(new_time - get_current_position())

# Main player interface
def open_player():
    global player_window, status_indicator
    
    player_window = tk.Toplevel()
    player_window.title("🎧 Audio Player")
    player_window.geometry("500x400")
    player_window.configure(bg="#2b2b2b")
    
    # Window close handling
    player_window.protocol("WM_DELETE_WINDOW", on_closing)

    # Frame for status and title
    header_frame = tk.Frame(player_window, bg="#2b2b2b")
    header_frame.pack(pady=(10, 5), fill="x", padx=10)
    
    # Status indicator (colored circle)
    status_indicator = tk.Label(header_frame, text="●", font=("Helvetica", 20), 
                                bg="#2b2b2b", fg="#00ff00", width=2, height=1)
    status_indicator.pack(side="left", padx=(0, 10))
    
    # Music title
    tk.Label(header_frame, textvariable=title_var, font=("Helvetica", 12, "bold"), 
             bg="#2b2b2b", fg="#ffffff", wraplength=400).pack(side="left", fill="x", expand=True)

    # Progress bar
    progress_frame = tk.Frame(player_window, bg="#2b2b2b")
    progress_frame.pack(pady=10, fill="x", padx=20)
    
    progress_bar = ttk.Progressbar(progress_frame, variable=progress_var, maximum=100, 
                                    mode='determinate', length=400)
    progress_bar.pack(fill="x")
    progress_bar.bind("<Button-1>", on_progress_click)
    
    # Time display
    tk.Label(progress_frame, textvariable=time_var, font=("Helvetica", 10), 
             bg="#2b2b2b", fg="#ffffff").pack(pady=(5, 0))

    # Volume
    volume_frame = tk.Frame(player_window, bg="#2b2b2b")
    volume_frame.pack(pady=10)
    
    tk.Label(volume_frame, text="Volume:", font=("Helvetica", 10), 
             bg="#2b2b2b", fg="#ffffff").pack(side="left", padx=(0, 10))
    
    volume_slider = tk.Scale(volume_frame, from_=0, to=1, resolution=0.01, orient="horizontal",
                             command=set_volume, bg="#2b2b2b", fg="#ffffff",
                             highlightbackground="#2b2b2b", troughcolor="#404040",
                             showvalue=False, length=300)
    volume_slider.pack(side="left")
    volume_slider.set(volume)

    # Time navigation buttons
    seek_frame = tk.Frame(player_window, bg="#2b2b2b")
    seek_frame.pack(pady=10)
    
    tk.Button(seek_frame, text="⏪ -10s", command=lambda: seek(-10), 
              bg="#404040", fg="#ffffff", activebackground="#555555", 
              font=("Helvetica", 10)).pack(side="left", padx=5)
    tk.Button(seek_frame, text="⏪ -5s", command=lambda: seek(-5), 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10)).pack(side="left", padx=5)
    tk.Button(seek_frame, text="⏩ +5s", command=lambda: seek(5), 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10)).pack(side="left", padx=5)
    tk.Button(seek_frame, text="⏩ +10s", command=lambda: seek(10), 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10)).pack(side="left", padx=5)

    # Main buttons
    btn_frame = tk.Frame(player_window, bg="#2b2b2b")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="⏮ Previous", command=previous_track, 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10), width=12).pack(side="left", padx=5)
    tk.Button(btn_frame, text="⏸ Pause (²)", command=toggle_pause, 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10), width=12).pack(side="left", padx=5)
    tk.Button(btn_frame, text="⏭ Next", command=next_track, 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10), width=12).pack(side="left", padx=5)

    # Mode buttons
    mode_frame = tk.Frame(player_window, bg="#2b2b2b")
    mode_frame.pack(pady=5)
    
    tk.Button(mode_frame, text="📄 Normal", command=toggle_normal, 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10), width=12).pack(side="left", padx=5)
    tk.Button(mode_frame, text="🔀 Random", command=toggle_random, 
              bg="#404040", fg="#ffffff", activebackground="#555555",
              font=("Helvetica", 10), width=12).pack(side="left", padx=5)

    # Change folder button
    tk.Button(player_window, text="📂 Change Folder", command=change_folder, 
              bg="#505050", fg="#ffffff", activebackground="#606060",
              font=("Helvetica", 10, "bold"), width=30).pack(pady=15)

    # Controls info
    tk.Label(player_window, text="Press ² key for Pause/Play", 
             font=("Helvetica", 9, "italic"), bg="#2b2b2b", fg="#888888").pack(pady=(5, 10))

    play_music(current_index)
    check_music_end()

def toggle_random():
    global random_mode
    random_mode = True
    messagebox.showinfo("Mode", "Random mode activated")

def toggle_normal():
    global random_mode
    random_mode = False
    played_tracks.clear()
    messagebox.showinfo("Mode", "Normal mode activated")

# Manual choice
def choose_folder():
    global selected_folder
    selected_folder = filedialog.askdirectory(title="Choose a music folder")
    if not selected_folder:
        root.quit()
        exit()
    if load_music_files(selected_folder):
        root.withdraw()
        open_player()
    else:
        messagebox.showerror("Error", "No music found in this folder")
        root.quit()
        exit()

# Random choice
def choose_random():
    global selected_folder
    parent = ask_for_music_folder()
    if not parent:
        root.quit()
        exit()
    subfolders = [os.path.join(parent, f) for f in os.listdir(parent) 
                  if os.path.isdir(os.path.join(parent, f))]
    if not subfolders:
        messagebox.showerror("Error", "No subfolders found.")
        root.quit()
        exit()
    selected_folder = random.choice(subfolders)
    if load_music_files(selected_folder):
        root.withdraw()
        open_player()
    else:
        messagebox.showerror("Error", "No music found")
        root.quit()
        exit()

# Choice interface
root = tk.Tk()
root.title("🎵 Mode Selection")
root.geometry("350x200")
root.configure(bg="#2b2b2b")

title_var = tk.StringVar()
title_var.set("No music")
progress_var = tk.DoubleVar()
time_var = tk.StringVar()
time_var.set("00:00 / 00:00")

tk.Label(root, text="Choose your playback mode", 
         font=("Helvetica", 12, "bold"), bg="#2b2b2b", fg="#ffffff").pack(pady=20)

tk.Button(root, text="🔁 Random Folder", command=choose_random, 
          bg="#404040", fg="#ffffff", activebackground="#555555",
          font=("Helvetica", 11), width=25, height=2).pack(pady=10)
tk.Button(root, text="📂 Choose Folder", command=choose_folder, 
          bg="#404040", fg="#ffffff", activebackground="#555555",
          font=("Helvetica", 11), width=25, height=2).pack(pady=10)

# Main window close handling
root.protocol("WM_DELETE_WINDOW", on_closing)

# Start keyboard listener thread
Thread(target=keyboard_listener, daemon=True).start()

root.mainloop()