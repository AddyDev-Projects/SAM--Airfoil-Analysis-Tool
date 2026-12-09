# SAM — Airfoil Analysis Tool

An interactive desktop application for generating, importing, and analyzing airfoils. Users can configure standard NACA 4-digit and 5-digit profiles or load custom `.dat` coordinate files, run multi-Reynolds number aerodynamic sweeps, and compare performance curves through a PyQt6 graphical interface.

The application uses **XFOIL** as its aerodynamic analysis backend.

> **Note:** Documentation is actively being expanded. Core modules, unit tests, and CI checks are in place, and comprehensive docstrings across all UI modules are being finalized.

## Features

- **Airfoil Generation & Import:**
  - Standard **NACA 4-digit** airfoils
  - Standard **NACA 5-digit** airfoils
  - Custom `.dat` coordinate file import
- **Asynchronous XFOIL Analysis:** Multi-Reynolds number sweeps run in background worker threads with single-airfoil and batch project progress dialogs.
- **Interactive Performance & Geometry Plots:**
  - Lift Coefficient vs. Angle of Attack (`Cl vs. Alpha`)
  - Drag Coefficient vs. Angle of Attack (`Cd vs. Alpha`)
  - Pitching Moment Coefficient vs. Angle of Attack (`Cm vs. Alpha`)
  - Drag Polar (`Cd vs. Cl`)
  - Airfoil Shape (`y/c` vs. `x/c`)
- **Plot & Airfoil Controls:** Toggle curve visibility, customize colors, modify angle-of-attack bounds, reset zoom across all plots, or inspect any chart in a full-size interactive dialog.
- **Multi-Window & Project Persistence:** Save and load `.json` project files into either the current workspace or a new window, and open fresh workspaces via `File > New Project`.

## Download & Run (Windows)

No Python installation is required to run the standalone build:

1. Go to the **[Releases](https://github.com/AddyDev-Projects/SAM--Airfoil-Analysis-Tool/releases)** page and download the latest **`SAM-Airfoil-Analysis-vX.X.X-win64.zip`**.
2. Extract the `.zip` archive to a folder of your choice.
3. Open the extracted folder and run **`SAM - Airfoil Analysis.exe`**.

> **Windows SmartScreen Note:** Because the executable is not signed with a commercial certificate, Windows Defender SmartScreen will typically display a *"Windows protected your PC"* prompt on first launch. Click **More info** → **Run anyway** to start the application.

## Technologies Used

- **Python** (3.10+)
- **PyQt6** — Desktop GUI framework
- **NumPy** — Airfoil coordinate geometry and numerical processing
- **Matplotlib** — Embedded interactive aerodynamic plotting
- **XFOIL** — Viscous/inviscid airfoil analysis solver
- **pytest & Ruff** — Unit testing, linting, and code formatting (automated via GitHub Actions CI)
- **PyInstaller / auto-py-to-exe** — Standalone Windows executable packaging

## Running & Building from Source

### Run with Python

1. Clone the repository:

```bash
git clone [https://github.com/AddyDev-Projects/SAM--Airfoil-Analysis-Tool.git](https://github.com/AddyDev-Projects/SAM--Airfoil-Analysis-Tool.git)
cd SAM--Airfoil-Analysis-Tool
```

2. Install the runtime dependencies:

```bash
pip install -r requirements.txt
```

3. Launch the application:

```bash
python main.py
```


## Project Structure

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── bin/
│   ├── pxplot.exe
│   ├── pyplot.exe
│   └── xfoil.exe
├── resources/
│   ├── app_icon.ico
│   └── app_icon.png
├── src/
│   ├── core/
│   │   ├── collect_data.py
│   │   └── foil_data.py
│   ├── ui/
│   │   ├── add_ui.py
│   │   ├── app_ui.py
│   │   ├── save_ui.py
│   │   ├── support_models.py
│   │   ├── support_widgets.py
│   │   └── update_ui.py
│   └── standards.py
├── tests/
│   ├── test_collect_data.py
│   └── test_foil_data.py
├── main.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
└── .gitignore
```

## Future Improvements

- Support for additional airfoil families (e.g., NACA 6-series)
- CSV/polar data export and enhanced plot comparison tools
- Complete docstring coverage across all UI modules

## Project Repository

GitHub: **https://github.com/AddyDev-Projects/SAM--Airfoil-Analysis-Tool**

## Acknowledgements

I would like to sincerely thank **[Maxon David Nazareth](https://www.linkedin.com/in/mdnazareth/)** and **Saianish** for their valuable help with the mathematical foundations and aerodynamic concepts used throughout this project.

## License

This project is licensed under the MIT License.