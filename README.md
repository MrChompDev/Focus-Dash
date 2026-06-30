# Focus Dash

A desktop productivity platform that combines focus timers, task management, sticky notes, ambient sounds, a whiteboard, and a focus lock system into one customizable workspace.

## Features

- **Focus Timers** -- Pomodoro, Deep Work, and Stopwatch modes with a circular progress indicator
- **Task Management** -- Add, organize, and track tasks with categories and priorities
- **Sticky Notes** -- Colorful notes board with auto-save
- **Whiteboard** -- Free-draw canvas with color picker and brush size controls
- **Calculator** -- Built-in expression evaluator
- **Ambient Sounds** -- White Noise, Pink Noise, Brown Noise, Rain, Forest, and Ocean
- **Focus Lock** -- Block distracting applications or create an allowlist to stay focused
- **Statistics** -- Track focus time, streaks, and session history
- **Themes** -- Dark, Light, Midnight Blue, and Forest Green color schemes
- **Customizable** -- Adjustable timer durations, font sizes, and audio volume
- **Keyboard Shortcuts** -- Ctrl+1-9 to navigate pages, Ctrl+L to toggle lock

## Requirements

- Python 3.13+ (64-bit)
- PySide6 >= 6.5.0
- pygame >= 2.5.0

## Installation

```bash
pip install PySide6 pygame
python launch.py
```

## Usage

Navigate using the sidebar on the left. The main sections are:

- **Focus** -- Dashboard, Timer, Tasks
- **Create** -- Notes, Whiteboard, Calculator
- **Insights** -- Statistics, Focus Lock, Settings

The sidebar also includes quick controls for the focus lock and ambient audio player.

### Focus Lock

The Focus Lock feature helps you stay focused by managing running applications:

- **Blocklist mode** -- Specify which apps to block (e.g., chrome.exe, discord.exe)
- **Allowlist mode** -- Specify which apps are allowed; everything else is blocked
- Running processes can be browsed and added to the blocklist with one click
- Auto-lock can be enabled to start the lock when a focus timer begins

## Project Structure

```
focus-dash/
  launch.py            Entry point
  requirements.txt     Python dependencies
  run.bat              Windows launcher
  data/                SQLite database and saved whiteboards
  assets/              Audio files for ambient sounds
  src/
    main.py            Application window, sidebar, and navigation
    database/          Database manager (SQLite)
    modules/
      timer/           Pomodoro, Deep Work, Stopwatch
      audio/           Ambient sound playback
      tasks/           Task CRUD operations
      notes/           Sticky note CRUD operations
      whiteboard/      Save and load whiteboard drawings
      analytics/       Focus session tracking and statistics
      lock/            Application blocking and allowlist management
    ui/
      dashboard.py     Main landing page with timer and stats
      tasks.py         Task list view
      notes.py         Sticky notes board
      whiteboard.py    Drawing canvas
      calculator.py    Expression calculator
      statistics.py    Focus analytics display
      lock.py          Focus lock configuration page
      settings.py      Application settings
```

## License

MIT
