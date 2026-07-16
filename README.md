# UV-Vis Optical Spectra Analyzer (R/T) 🌈

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pv-optical-spectra.streamlit.app/)

**Reflectance Measure**
<img width="1732" height="931" alt="image" src="https://github.com/user-attachments/assets/b6ea1c99-a573-41bd-a558-651ee799fbab" />

**Transmittance Measure**
<img width="1716" height="922" alt="image" src="https://github.com/user-attachments/assets/fbfccbba-94bb-4526-9335-2b331f2954e4" />


## 📌 Overview
This Streamlit-based web application provides a streamlined interface for processing and analyzing UV-Vis optical spectroscopy data. Specifically tailored for thin-film and photovoltaic materials research, the tool automates the parsing of raw Reflectance (R) and Transmittance (T) datasets to generate interactive comparative spectra and publication-ready Excel reports.

## 🔬 Scientific Features
* **Automated Data Parsing:** Bypasses proprietary spectrometer headers using robust `pandas` logic to extract raw Wavelength ($nm$) vs. Intensity ($\%$) data directly from `.txt` and `.csv` files.
* **Interactive Spectral Comparison:** Superimposes multiple optical spectra in real-time using Plotly, allowing researchers to quickly evaluate band-edge shifts, transmission windows, and optical absorption properties across different sample batches.
* **Global & Local Axis Control:** Features axis-inversion capabilities to seamlessly switch between different plotting standards depending on the specific optical property being analyzed.
* **Advanced Data Export:** Automatically compiles massive datasets into a single `.xlsx` report. Like other tools in this suite, it injects **natively editable Excel scatter charts** (via `xlsxwriter`), drastically reducing post-processing time.

## 🛠️ Tech Stack
* **Language:** Python 3.13
* **Framework:** Streamlit
* **Data Processing:** Pandas
* **Visualization:** Plotly (Interactive Web), XlsxWriter (Native Excel Charts)

## 🚀 Usage
Upload raw spectrophotometer data files (`.txt` or `.csv`). The application expects the first line to be the sample name, the second line to contain headers (e.g., "Wavelength nm.", "T%"), followed by comma-separated numerical data. Use the interactive dashboard to customize axis labels, compare spectra, and download the aggregated Excel report.
