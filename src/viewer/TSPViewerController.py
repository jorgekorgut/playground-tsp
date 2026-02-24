import tkinter as tk
from typing import Optional, List, Callable, Dict, Any
from enum import Enum
from utils.EventEmitter import EventEmitter


class ControllerEvent(Enum):
    """Events emitted by TSPViewerController."""
    STEP = "step"
    RESET = "reset"

class TSPViewerController(EventEmitter):
    """Control panel for stepping through tours with Play and Step buttons."""

    def __init__(self, viewer=None, root: Optional[tk.Tk] = None):
        super().__init__()
        self.viewer = viewer
        self.root = root
        self.tour: Optional[List[int]] = None
        self.is_playing = False
        self.play_speed = 10  # milliseconds between steps
        self.after_id: Optional[str] = None
        
        # UI elements (created in setup_ui when root is available)
        self.frame: Optional[tk.Frame] = None
        self.play_button: Optional[tk.Button] = None
        self.step_button: Optional[tk.Button] = None
        self.speed_entry: Optional[tk.Entry] = None
        self.status_label: Optional[tk.Label] = None
        
        # Setup UI if root is provided
        if root is not None:
            self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup the UI components. Called when root window is available."""
        if not self.root:
            return

        # Create control frame on right side
        self.frame = tk.Frame(self.root, bg="lightgray", width=120)
        self.frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        self.frame.pack_propagate(False)

        # Play/Pause button
        self.play_button = tk.Button(
            self.frame,
            text="▶ Play",
            command=self.toggle_play,
            width=12,
            font=("Segoe UI", 9),
        )
        self.play_button.pack(side=tk.TOP, padx=5, pady=5)

        # Step Forward button
        self.step_button = tk.Button(
            self.frame,
            text="⏭ Step",
            command=self.step_forward,
            width=12,
            font=("Segoe UI", 9),
        )
        self.step_button.pack(side=tk.TOP, padx=5, pady=5)

        # Reset button
        reset_button = tk.Button(
            self.frame,
            text="⏮ Reset",
            command=self.reset,
            width=12,
            font=("Segoe UI", 9),
        )
        reset_button.pack(side=tk.TOP, padx=5, pady=5)

        # Speed input (milliseconds per step)
        tk.Label(self.frame, text="Speed (ms):", bg="lightgray", font=("Segoe UI", 8)).pack(side=tk.TOP, padx=5, pady=2)
        
        # Register validation command for integers only
        vcmd = (self.root.register(self._validate_int), '%S', '%P')
        
        self.speed_entry = tk.Entry(
            self.frame,
            width=12,
            font=("Segoe UI", 9),
            validate='key',
            validatecommand=vcmd
        )
        self.speed_entry.insert(0, str(self.play_speed))
        self.speed_entry.pack(side=tk.TOP, padx=5, pady=2)
        self.speed_entry.bind("<KeyRelease>", self._on_speed_entry_change)
        self.speed_entry.bind("<FocusOut>", self._on_speed_entry_change)

    def set_tour(self, tour: List[int]) -> None:
        """Set a tour to step through."""
        self.tour = tour
        self.is_playing = False
        self.play_button.config(text="▶ Play")

    def step_forward(self) -> None:
        # Emit step event
        self.emit(ControllerEvent.STEP,{})
    
    def reset(self) -> None:
        self.pause()
        self.emit(ControllerEvent.RESET, {})

    def play(self) -> None:
        """Start auto-playing through the tour."""
        self.is_playing = True
        self.play_button.config(text="⏸ Pause")
        self._auto_step()

    def pause(self) -> None:
        """Pause auto-playing."""
        self.is_playing = False
        self.play_button.config(text="▶ Play")
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def toggle_play(self) -> None:
        """Toggle between play and pause."""
        
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def _auto_step(self) -> None:
        """Automatically step forward at the set interval."""
        if not self.is_playing:
            return

        if self.play_speed == 0:
            self.step_forward()
            self._auto_step()  # Immediately step again
        else:
            self.step_forward()
            self.after_id = self.root.after(self.play_speed, self._auto_step)

    def _on_speed_change(self, value: str) -> None:
        self.play_speed = int(value)

    def _validate_int(self, char: str, text: str) -> bool:
        if text == "":
            return True
        try:
            int(text)
            return True
        except ValueError:
            return False

    def _on_speed_entry_change(self, event=None) -> None:
        try:
            value = int(self.speed_entry.get())
            if value >= 0:
                self.play_speed = value
            else:
                self.speed_entry.delete(0, tk.END)
                self.speed_entry.insert(0, str(self.play_speed))
        except ValueError:
            self.speed_entry.delete(0, tk.END)
            self.speed_entry.insert(0, str(self.play_speed))
