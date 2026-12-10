# IEX Day-Ahead Market (DAM) Plot Downloader

A lightweight, multi-threaded Python script to bulk-download **Aggregate Demand-Supply (Buy/Sell Curve)** plots from the Indian Energy Exchange (IEX) for every 15-minute time block across a specified date range.

## ✨ Features

* **Full Day Coverage:** Automatically iterates through all 96 15-minute blocks (`00:00–00:15` to `23:45–24:00`) for each day.
* **Custom Filtering:** Download specific date ranges or target only specific 15-minute blocks.
* **Resume Support:** Automatically skips files that already exist locally, making it safe to stop and re-run after network interruptions.
* **Concurrent Downloads:** Uses multi-threading with automatic retry logic and backoff to handle transient network errors gracefully.
* **Organized Output:** Automatically structures downloaded images into clean, date-based subdirectories.

---

## 🛠️ Setup on a New Machine

### 1. Prerequisites
Ensure you have **Python 3.7+** installed on your machine. You can verify your installation by running:
```bash
python --version
# or on Linux/macOS:
python3 --version
```

### 2. Project Setup & Dependencies
1. Save the script to a folder on your machine as `iex_dam_plots.py`.
2. Open your terminal or command prompt and navigate to that folder:
   ```bash
   cd path/to/your/folder
   ```
3. *(Optional, Recommended)* Create and activate a virtual environment:
   ```bash
   # Create virtual environment
   python -m venv venv

   # Activate on Windows:
   venv\Scripts\activate

   # Activate on macOS/Linux:
   source venv/bin/activate
   ```
4. Install the only required third-party library (`requests`):
   ```bash
   pip install requests
   ```

---

## 🚀 Usage

### Basic Run (Default Settings)
Runs with default dates (`01-01-2026` to `30-01-2026`) and saves plots to a folder named `iex_dam_plots`:
```bash
python iex_dam_plots.py
```

### Common Examples

**1. Download a custom date range:**
*(Note: Dates must be in `DD-MM-YYYY` format)*
```bash
python iex_dam_plots.py --start 01-02-2026 --end 15-02-2026
```

**2. Save to a custom output directory:**
```bash
python iex_dam_plots.py --start 01-01-2026 --end 05-01-2026 --out ./my_iex_data
```

**3. Download specific 15-minute time blocks only:**
Pass the start time(s) of the blocks in `HH:MM` format (e.g., midnight and noon):
```bash
python iex_dam_plots.py --start 05-01-2026 --end 10-01-2026 --blocks 00:00 12:00 18:30
```

**4. Adjust download speed (worker threads):**
```bash
python iex_dam_plots.py --start 01-01-2026 --end 05-01-2026 --workers 6
```
> **Note:** Keep `--workers` relatively small (e.g., `4` to `8`) to avoid rate-limiting or timeouts from the IEX server.

---

## ⚙️ Command-Line Arguments

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--start` | `01-01-2026` | Start date in `DD-MM-YYYY` format. |
| `--end` | `30-01-2026` | End date in `DD-MM-YYYY` format (inclusive). |
| `--out` | `iex_dam_plots` | Path to the output directory where folders/images will be saved. |
| `--blocks` | *All 96 blocks* | Space-separated list of block start times (`HH:MM`), e.g., `00:00 06:15`. |
| `--workers` | `4` | Number of concurrent download threads. |
| `-h`, `--help` | — | Display the built-in help message and exit. |

---

## 📂 Output Structure

Downloaded plots are organized by date (`YYYY-MM-DD`) inside your output directory:

```text
iex_dam_plots/
├── 2026-01-01/
│   ├── BuySellCurve20260101_0000-0015.jpeg
│   ├── BuySellCurve20260101_0015-0030.jpeg
│   └── ...
├── 2026-01-02/
│   ├── BuySellCurve20260102_0000-0015.jpeg
│   └── ...
```

---

## 🔍 Troubleshooting

* **`missing (400)` or `missing (404)` in console output:** The plot for that specific date/time block has not been published on the IEX server yet, or the date is in the future.
* **`failed` in console output:** The request timed out after 3 retry attempts. Simply re-run the exact same command—already downloaded images will be skipped, and the script will retry the missing ones.
