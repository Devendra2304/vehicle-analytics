# Vehicle Detection & Traffic Analytics

A real-time vehicle detection and traffic analytics system built using NVIDIA DeepStream, Python, PostgreSQL, FastAPI, React, and MediaMTX.

The project processes traffic camera streams, detects and tracks vehicles, identifies line-crossing events, stores traffic analytics in a database, and displays the results through a web-based dashboard.

## Project Overview

VehicleVision is designed to demonstrate an end-to-end computer vision pipeline for traffic monitoring.

The system uses NVIDIA DeepStream for GPU-accelerated vehicle detection and tracking. It processes incoming camera streams, identifies vehicles crossing configured virtual lines, and records traffic events for analytics and visualization.

## Key Features

- **Vehicle Detection:** Detects vehicles using NVIDIA TrafficCamNet.
- **Multi-Object Tracking:** Uses the NvDCF tracker to maintain vehicle tracking IDs across video frames.
- **Line-Crossing Analytics:** Uses NVIDIA `nvdsanalytics` to detect vehicles crossing configured virtual lines.
- **Duplicate Event Prevention:** Prevents repeated reporting of the same vehicle crossing event.
- **Database Integration:** Stores vehicle crossing events in PostgreSQL.
- **Asynchronous Database Writing:** Uses a background database writer to avoid blocking the video processing pipeline.
- **Live Video Streaming:** Uses MediaMTX to distribute the traffic camera stream.
- **REST API:** Provides analytics and event data to the frontend.
- **Interactive Dashboard:** Displays vehicle statistics, traffic direction charts, recent events, and live camera video.

## System Architecture

```text
             Traffic Camera / Input Video
                        |
                        v
                  MediaMTX
                        |
                  RTSP Stream
                        |
                        v
              NVIDIA DeepStream 9.2
                        |
             +----------+----------+
             |                     |
             v                     v
       TrafficCamNet           NvDCF Tracker
       Vehicle Detection       Object Tracking
             |                     |
             +----------+----------+
                        |
                        v
                 nvdsanalytics
                Line-Crossing Events
                        |
                        v
                 AnalyticsProbe
                        |
                        v
              Asynchronous DB Writer
                        |
                        v
                   PostgreSQL
                        |
                        v
                  Backend API
                        |
                        v
                 React Dashboard
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
      Statistics     Event Table   Traffic Charts

MediaMTX -------- HLS Video --------> React Dashboard
```

## Technology Stack

| Component | Technology |
|---|---|
| Computer Vision Pipeline | NVIDIA DeepStream 9.2 |
| Vehicle Detection | NVIDIA TrafficCamNet |
| Object Tracking | NvDCF |
| Traffic Analytics | nvdsanalytics |
| Pipeline Development | Python |
| Database | PostgreSQL |
| Database Integration | Python |
| Backend | FastAPI |
| Frontend | React.js |
| Video Streaming | MediaMTX |
| Video Protocols | RTSP, HLS |
| Frontend Video Playback | HLS.js |
| Charts | Recharts |
| Containerization | Docker |
| Development Environment | Ubuntu on WSL 2 |

## Project Workflow

1. The traffic camera video stream is made available through MediaMTX.
2. DeepStream receives the stream using RTSP.
3. TrafficCamNet detects vehicles in incoming frames.
4. NvDCF assigns and maintains tracking IDs for detected vehicles.
5. The `nvdsanalytics` component detects configured line-crossing events.
6. A custom Python metadata probe extracts crossing information.
7. Duplicate crossing events are filtered using tracking IDs and line labels.
8. Events are sent to a background database writer.
9. PostgreSQL stores the traffic event records.
10. The backend exposes analytics and event information through REST API endpoints.
11. The React dashboard fetches the data and presents traffic statistics, charts, and recent events.
12. MediaMTX provides the live camera stream to the dashboard through HLS.

## Dashboard

The web dashboard provides:

- Total unique vehicles
- Upward vehicle crossings
- Downward vehicle crossings
- Recent event count
- Traffic direction visualization
- Recent vehicle crossing records
- Live traffic camera feed

## API Endpoints

The dashboard currently consumes the following endpoints:

| Endpoint | Description |
|---|---|
| `GET /api/analytics` | Retrieves traffic analytics and summary statistics |
| `GET /api/events?limit=10` | Retrieves recent vehicle crossing events |

The frontend refreshes the analytics and recent events periodically.

## Project Structure

```text
vehicle-analytics/
│
├── backend/
│   └── main.py
│
├── configs/
│   ├── db_writer.py
│   ├── rtsp_source.yaml
│   ├── vehicle_analytics.txt
│   ├── vehicle_detect.txt
│   ├── vehicle_flow.py
│   ├── vehicle_infer.txt
│   └── config_tracker_NvDCF_perf.yml
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── ...
│
├── input/
│
├── mediamtx/
│   └── mediamtx.yml
│
├── models/
│   └── labels.txt
│
├── output/
│
├── .gitignore
└── README.md
```

## Prerequisites

Before running the project, make sure you have:

- Windows 11 or a compatible Linux environment.
- WSL 2 with Ubuntu.
- Docker Desktop with WSL integration.
- NVIDIA GPU with compatible NVIDIA drivers.
- NVIDIA DeepStream 9.2 container image.
- Python 3.
- Node.js and npm.
- PostgreSQL.

**Note:** DeepStream requires a compatible NVIDIA GPU and driver environment. The model engine and GPU configuration may need to be prepared for the target system.

## Configuration

Before starting the pipeline, configure the following:

1. **RTSP Source:** Update `configs/rtsp_source.yaml` with the appropriate camera stream URL.
2. **Vehicle Detection:** Configure the TrafficCamNet model and inference settings in `configs/vehicle_infer.txt`.
3. **Object Tracking:** Configure NvDCF in `configs/config_tracker_NvDCF_perf.yml`.
4. **Line-Crossing Analytics:** Define virtual lines and analytics settings in `configs/vehicle_analytics.txt`.
5. **MediaMTX:** Configure RTSP and HLS settings in `mediamtx/mediamtx.yml`.
6. **Database:** Configure PostgreSQL connection settings for the database writer and backend.

## Running the Project

The system consists of three main services:

### 1. Start MediaMTX

Start the MediaMTX container using the project configuration.

The configured stream endpoints are:

- RTSP: `rtsp://127.0.0.1:8556/traffic`
- HLS: `http://localhost:8890/traffic/index.m3u8`

### 2. Start the DeepStream Pipeline

Enter the DeepStream container and run the vehicle analytics pipeline:

```bash
python3 /workspace/configs/vehicle_flow.py
```

The pipeline starts processing the incoming RTSP stream and generates vehicle crossing events.

### 3. Start the Backend and Frontend

Start the backend API and React development server using their respective project environments.

The dashboard communicates with the backend at:

```text
http://localhost:8000
```

Open the frontend in your browser to view the traffic analytics dashboard.

## Future Improvements

- Synchronization of processed DeepStream video with dashboard analytics.
- Publishing annotated video output from the DeepStream pipeline.
- Improved real-time analytics and visualization.
- Deployment on a production server with live traffic camera integration.

## Learning Outcomes

This project demonstrates practical implementation of:

- Real-time computer vision pipelines.
- GPU-accelerated video processing.
- Object detection and multi-object tracking.
- Video streaming using RTSP and HLS.
- Event-driven processing and asynchronous database operations.
- REST API development.
- Full-stack dashboard integration.
- Containerized development environments.

## Author

**Devendra Ahire**

GitHub: [Devendra2304](https://github.com/Devendra2304)

Project Repository: [Vehicle Detection & Traffic Analytics](https://github.com/Devendra2304/vehicle-analytics)

---

*Developed as a computer vision and traffic analytics project.*
