# LAN Share

### Local Network File Transfer System

<p align="center">
  A modern and intuitive file-sharing application designed for seamless device-to-device transfers over a local network.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Windows-lightgrey?style=for-the-badge&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/Network-LAN-success?style=for-the-badge" alt="LAN">
  <img src="https://img.shields.io/badge/Storage-Local-orange?style=for-the-badge" alt="Local Storage">
</p>

---

## Overview

**LAN Share** is a browser-based local network file-sharing solution that enables users to transfer files between computers and compatible mobile devices connected to the same network.

The application combines a modern web interface with a Python backend to provide a convenient file-sharing experience without depending on external cloud storage services.

Whether sharing documents, images, videos, or other files, LAN Share aims to make local transfers simple, accessible, and efficient.

## Key Features

| Feature | Description |
|---|---|
| Device Discovery | Identify available devices on the local network |
| Device Selection | Choose the intended recipient device |
| Drag & Drop | Convenient file selection and sharing |
| QR Connectivity | Access the application from mobile devices |
| Live Interface | Modern interface with interactive animations |
| Transfer Status | Monitor file-sharing activity |
| Local Network | Designed for transfers within the same network |
| Cloud Independent | No cloud storage dependency |

## Interface

_Add screenshots of your actual application below._

<p align="center">
  <img src="screenshots/dashboard.png" alt="LAN Share Dashboard" width="90%">
</p>

<p align="center">
  <i>LAN Share — Main Dashboard</i>
</p>

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python |
| Web Framework | Flask (if used by the implementation) |
| Frontend | HTML5, CSS3, JavaScript |
| Communication | Local Network |
| Mobile Access | QR Code |

## System Requirements

- Windows 10 / Windows 11
- Python 3.10 or later
- Modern web browser
- Active local Wi-Fi or Ethernet network
- Devices connected to the same network

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/kanumulah-del/LAN-File-share.git
```

### 2. Navigate to the project directory

```bash
cd LAN-File-share/LAN-Share
```

### 3. Create a virtual environment

```bash
py -m venv .venv
```

### 4. Install dependencies

```bash
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. Start the application

```bash
.\.venv\Scripts\python.exe app.py
```

### 6. Access LAN Share

Open the local application URL displayed in your terminal.

To access the application from another device, use the host computer's LAN address and the configured application port.

Ensure that the host firewall allows the required local network connection.

## How It Works

1. Start the LAN Share application on the host computer.
2. Connect other devices to the same local network.
3. Open the application from a compatible browser.
4. Discover available devices.
5. Select the intended recipient.
6. Select or drag and drop files.
7. Start the transfer and monitor its status.

## Privacy & Security

LAN Share is designed to keep file-sharing independent of cloud storage.

- Transfers are intended to operate over the local network.
- No external cloud storage is required.
- Files should remain within the participating devices and host environment.
- Device access should be restricted to trusted network participants.

**Security note:** Local network operation alone does not guarantee encryption, authentication, or protection against unauthorized access. These depend on the application's actual security implementation and network configuration.

## Project Structure

```text
LAN-Share/
│
├── app.py
├── requirements.txt
├── templates/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── screenshots/
└── README.md
```

*The directory tree is illustrative; refer to the actual repository for the complete structure.*

## Future Development

- Secure device pairing and authentication
- Encrypted local file transfers
- Improved network device discovery
- Multiple simultaneous transfers
- Transfer history and management
- Enhanced mobile compatibility
- Cross-platform desktop support

## Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Submit a pull request.

## License

See the repository's license file for applicable usage and distribution terms.

---

<p align="center">
  <b>LAN Share</b><br>
  Making local file sharing simpler.
</p>

<p align="center">
  Developed with Python and Web Technologies.
</p>
