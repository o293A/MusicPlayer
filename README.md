# 🎧 Music Player

A feature-rich audio player with keyboard controls, progress tracking, and folder management. Supports MP3, WAV, OGG, and FLAC formats.

## ✨ Features

### 🎵 Playback Controls
- **Play/Pause**: Toggle with `²` key globally
- **Next/Previous**: Navigate through playlist
- **Seek**: Jump ±5s or ±10s in track
- **Progress Bar**: Click anywhere to jump to that position
- **Volume Control**: Slider with real-time adjustment

### 🔀 Playback Modes
- **Normal Mode**: Sequential playback
- **Random Mode**: Shuffle without repeats until all tracks played

### 📁 Folder Management
- **Random Folder**: Pick a random subfolder from parent directory
- **Choose Folder**: Manually select music folder
- **Change Folder**: Switch folders during playback

### 🎨 Visual Interface
- **Status Indicator**: Green (playing) / Red (paused) circle
- **Track Info**: Current song title display
- **Time Display**: Current position / Total duration
- **Dark Theme**: Clean, modern interface

### 📊 Advanced Features
- **Auto-play**: Automatically plays next track when current finishes
- **Duration Detection**: Accurate track lengths via Mutagen
- **Window Management**: Smart window behavior on pause
- **Persistent Controls**: Window stays in background during playback

## 📦 Installation

### Requirements
```bash
pip install pygame pynput keyboard mutagen
```

### Optional (for better format support)
```bash
pip install mutagen  # For accurate track durations
```

## 🚀 Usage

### Launch
```bash
python MusicPlayer.py
```

### First Run
1. **Select Mode**:
   - 🔁 Random Folder: Choose parent folder, app picks random subfolder
   - 📂 Choose Folder: Manually select music folder

2. **Player Opens**:
   - Music starts automatically
   - Controls become available

### Controls

**Keyboard**:
- `²` key: Pause/Resume (global hotkey - works anywhere)

**Mouse**:
- Progress bar: Click to jump to position
- Volume slider: Drag to adjust volume
- Buttons: Click for respective actions

### Navigation
- **⏮ Previous**: Go to previous track
- **⏸ Pause**: Toggle play/pause
- **⏭ Next**: Go to next track
- **⏪ -10s / -5s**: Jump backwards
- **⏩ +5s / +10s**: Jump forward

### Modes
- **📄 Normal**: Play tracks in order
- **🔀 Random**: Shuffle mode

## 🎯 Supported Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| MP3 | `.mp3` | Full support |
| WAV | `.wav` | Uncompressed audio |
| OGG | `.ogg` | Ogg Vorbis |
| FLAC | `.flac` | Lossless audio |

## 📁 Folder Structure Example

```
Music/
├── Rock/
│   ├── song1.mp3
│   └── song2.mp3
├── Jazz/
│   ├── track1.flac
│   └── track2.flac
└── Electronic/
    └── beat1.wav
```

**Random Folder Mode**: Select `Music/`, app will randomly pick Rock, Jazz, or Electronic

## 🔧 Technical Details

- **Engine**: Pygame mixer for audio playback
- **Hotkeys**: pynput + keyboard for global controls
- **Metadata**: Mutagen for duration extraction
- **GUI**: Tkinter with custom styling
- **Threading**: Separate thread for keyboard listener

## ⚙️ Configuration

### Default Settings
- **Volume**: 50%
- **Window Size**: 500x400px (expands to 500x400 on pause)
- **Theme**: Dark (#2b2b2b background)
- **Update Rate**: 100ms progress bar updates

## 🎨 Interface Elements

### Status Indicator
- 🟢 **Green Circle**: Music playing
- 🔴 **Red Circle**: Music paused

### Window Behavior
- **Playing**: Compact mode, stays in background
- **Paused**: Expands to show all controls, comes to foreground
- **Resume**: Returns to original size and position

## ⚠️ Troubleshooting

### No sound
- Check system volume
- Verify audio files are valid
- Try different audio format
- Ensure no other app is using audio device

### ² key not working
- Ensure keyboard library has proper permissions
- Check if another app is using the same hotkey
- Try restarting the application

### "No music found in folder"
- Verify folder contains supported audio files
- Check file extensions match: .mp3, .wav, .ogg, .flac
- Ensure files aren't corrupted

### Duration shows as 00:00
- Install mutagen: `pip install mutagen`
- Some formats may not support duration detection
- Player will still work, just without time display

### Progress bar not clickable
- Ensure track has valid duration
- Try restarting the track
- Check if file is corrupted

## 📝 Features in Detail

### Random Mode
- Tracks entire playlist
- Ensures all songs play before repeating
- Automatically clears history when all played
- True shuffle without immediate repeats

### Seek Function
- Prevents seeking beyond track boundaries
- Reloads track at new position
- Maintains playback state (playing/paused)
- Accurate timing preservation

### Window Management
- Saves window geometry before pause
- Restores exact position on resume
- Prevents window flickering
- Maintains z-order (front/back position)

## 🔐 Privacy

- No internet connection required
- No data collection
- Fully offline operation
- Local file access only

---

**Version**: 1.0  
**Python**: 3.7+  
**Dependencies**: pygame, pynput, keyboard, mutagen (optional)  
**Platform**: Windows, macOS, Linux  
**Made by**: Loïs Beeckmans & IA