import csv
import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")


def list_csv_files(data_dir=DATA_DIR):
	if not os.path.isdir(data_dir):
		return []
	return sorted([f for f in os.listdir(data_dir) if f.lower().endswith(".csv")])


def _to_float(value):
	try:
		if value is None:
			return math.nan
		value = str(value).strip()
		return float(value) if value else math.nan
	except Exception:
		return math.nan


def _find_column(headers, options):
	lowered = {h.lower(): h for h in headers}
	for opt in options:
		if opt in lowered:
			return lowered[opt]
	for h in headers:
		hl = h.lower()
		if any(opt in hl for opt in options):
			return h
	return None


def load_csv(path):
	with open(path, "r", newline="", encoding="utf-8-sig") as f:
		reader = csv.DictReader(f)
		rows = list(reader)
		headers = reader.fieldnames or []

	if not rows:
		return {"time": np.array([]), "sensor": {}, "camera": {}, "estimated": {}}

	time_col = _find_column(headers, ["time", "timestamp", "t"])

	def find_axis(group, axis):
		candidates = [f"{group}_{axis}", f"{group}{axis}", f"{group} {axis}", f"{group}-{axis}"]
		col = _find_column(headers, candidates)
		if col:
			return col
		for h in headers:
			hl = h.lower().replace("_", " ").replace("-", " ")
			if group in hl and axis in hl:
				return h
		return None

	parsed = {"time": [], "sensor": {"x": [], "y": [], "z": []}, "camera": {"x": [], "y": [], "z": []}, "estimated": {"x": [], "y": [], "z": []}}
	for i, row in enumerate(rows):
		parsed["time"].append(_to_float(row.get(time_col)) if time_col else float(i))
		for group in ("sensor", "camera", "estimated"):
			for axis in ("x", "y", "z"):
				col = find_axis(group, axis)
				parsed[group][axis].append(_to_float(row.get(col)) if col else math.nan)

	time = np.asarray(parsed["time"], dtype=float)
	if len(time) and np.isnan(time).all():
		time = np.arange(len(time), dtype=float)
	return {"time": time, "sensor": {ax: np.asarray(vals, dtype=float) for ax, vals in parsed["sensor"].items()}, "camera": {ax: np.asarray(vals, dtype=float) for ax, vals in parsed["camera"].items()}, "estimated": {ax: np.asarray(vals, dtype=float) for ax, vals in parsed["estimated"].items()}}


def finite_diff(values, time):
	values = np.asarray(values, dtype=float)
	time = np.asarray(time, dtype=float)
	if len(values) < 2:
		return np.zeros_like(values)
	if np.isnan(time).all():
		time = np.arange(len(values), dtype=float)
	values = np.nan_to_num(values, nan=0.0)
	return np.nan_to_num(np.gradient(values, time, edge_order=1), nan=0.0)


class DataProcessorApp(tk.Tk):
	def __init__(self):
		super().__init__()
		self.title("Data Processor")
		self.geometry("1400x900")
		self.csv_files = []
		self.current_data = None
		self.current_path = None
		self.playing = False
		self.play_index = 0
		self.after_id = None
		self._build_ui()
		self._refresh_files()

	def _build_ui(self):
		root = ttk.Frame(self, padding=8)
		root.pack(fill=tk.BOTH, expand=True)
		left = ttk.Frame(root)
		left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
		ttk.Label(left, text="CSV files in data folder").pack(anchor="w")
		self.file_list = tk.Listbox(left, height=20, exportselection=False)
		self.file_list.pack(fill=tk.Y)
		self.file_list.bind("<<ListboxSelect>>", self._on_select)
		btns = ttk.Frame(left)
		btns.pack(fill=tk.X, pady=(8, 0))
		ttk.Button(btns, text="Refresh", command=self._refresh_files).pack(fill=tk.X)
		ttk.Button(btns, text="Open...", command=self._open_file_dialog).pack(fill=tk.X, pady=4)
		ttk.Button(btns, text="Process data", command=self.process_selected).pack(fill=tk.X)
		playback = ttk.LabelFrame(left, text="Playback")
		playback.pack(fill=tk.X, pady=10)
		ttk.Button(playback, text="Start", command=self.start_playback).pack(fill=tk.X)
		ttk.Button(playback, text="Stop", command=self.stop_playback).pack(fill=tk.X, pady=2)
		ttk.Button(playback, text="Rewind", command=self.rewind).pack(fill=tk.X)
		ttk.Button(playback, text="Forward", command=self.forward).pack(fill=tk.X, pady=2)
		self.status = ttk.Label(left, text="Ready", wraplength=260)
		self.status.pack(fill=tk.X, pady=(10, 0))
		right = ttk.Frame(root)
		right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
		self.figure, self.axes = plt.subplots(3, 2, figsize=(10, 8), sharex="col")
		self.canvas = FigureCanvasTkAgg(self.figure, master=right)
		self.canvas.draw()
		self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
		NavigationToolbar2Tk(self.canvas, right)
		self._init_plots()

	def _init_plots(self):
		for i, title in enumerate(["Sensor", "Camera", "Estimated"]):
			self.axes[i, 0].set_title(f"{title} Position")
			self.axes[i, 1].set_title(f"{title} Velocity / Acceleration")
			self.axes[i, 0].set_ylabel("Position")
			self.axes[i, 1].set_ylabel("Derived")
			self.axes[i, 1].set_xlabel("Time")

	def _refresh_files(self):
		self.csv_files = list_csv_files()
		self.file_list.delete(0, tk.END)
		for file in self.csv_files:
			self.file_list.insert(tk.END, file)
		self.status.config(text=f"Found {len(self.csv_files)} CSV file(s) in data folder.")

	def _open_file_dialog(self):
		path = filedialog.askopenfilename(initialdir=DATA_DIR, filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
		if path:
			self.current_path = path
			self._load_and_plot(path)

	def _on_select(self, _event=None):
		sel = self.file_list.curselection()
		if sel:
			self.current_path = os.path.join(DATA_DIR, self.csv_files[sel[0]])

	def process_selected(self):
		if not self.current_path:
			sel = self.file_list.curselection()
			if sel:
				self.current_path = os.path.join(DATA_DIR, self.csv_files[sel[0]])
		if not self.current_path:
			messagebox.showinfo("Data Processor", "Select a CSV file first.")
			return
		self._load_and_plot(self.current_path)

	def _load_and_plot(self, path):
		self.current_data = load_csv(path)
		self.play_index = 0
		self._plot_all()
		self.status.config(text=f"Loaded {os.path.basename(path)}")

	def _plot_all(self):
		if not self.current_data:
			return
		time = self.current_data["time"]
		for i, group in enumerate(["sensor", "camera", "estimated"]):
			ax_pos = self.axes[i, 0]
			ax_derived = self.axes[i, 1]
			ax_pos.clear(); ax_derived.clear()
			x = self.current_data[group]["x"]
			y = self.current_data[group]["y"]
			z = self.current_data[group]["z"]
			vx = finite_diff(x, time); vy = finite_diff(y, time); vz = finite_diff(z, time)
			ax = finite_diff(vx, time); ay = finite_diff(vy, time); az = finite_diff(vz, time)
			ax_pos.plot(time, x, label="x"); ax_pos.plot(time, y, label="y"); ax_pos.plot(time, z, label="z")
			ax_pos.legend(fontsize=8); ax_pos.grid(True, alpha=0.3)
			ax_derived.plot(time, np.sqrt(vx**2 + vy**2 + vz**2), label="velocity")
			ax_derived.plot(time, np.sqrt(ax**2 + ay**2 + az**2), label="acceleration")
			ax_derived.legend(fontsize=8); ax_derived.grid(True, alpha=0.3)
		self.figure.tight_layout(pad=2.0)
		self.canvas.draw_idle()

	def _update_playback_view(self):
		if not self.current_data or len(self.current_data["time"]) == 0:
			return
		t = self.current_data["time"][max(0, min(self.play_index, len(self.current_data["time"]) - 1))]
		for i in range(3):
			self.axes[i, 0].axvline(t, color="black", linestyle="--", alpha=0.4)
			self.axes[i, 1].axvline(t, color="black", linestyle="--", alpha=0.4)
		self.canvas.draw_idle()

	def start_playback(self):
		if not self.current_data or self.playing:
			return
		self.playing = True
		self._play_step()

	def _play_step(self):
		if not self.playing or not self.current_data:
			return
		self.play_index = min(self.play_index + 1, len(self.current_data["time"]) - 1)
		self._plot_all()
		self._update_playback_view()
		if self.play_index < len(self.current_data["time"]) - 1:
			self.after_id = self.after(100, self._play_step)
		else:
			self.playing = False

	def stop_playback(self):
		self.playing = False
		if self.after_id:
			try:
				self.after_cancel(self.after_id)
			except Exception:
				pass
			self.after_id = None

	def rewind(self):
		self.stop_playback()
		if self.current_data is not None:
			self.play_index = max(0, self.play_index - 10)
			self._plot_all()

	def forward(self):
		self.stop_playback()
		if self.current_data is not None:
			self.play_index = min(len(self.current_data["time"]) - 1, self.play_index + 10)
			self._plot_all()


def main():
	os.makedirs(DATA_DIR, exist_ok=True)
	app = DataProcessorApp()
	app.mainloop()


if __name__ == "__main__":
	main()
