import { useEffect, useRef, useState } from "react";
import Hls from "hls.js";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import "./App.css";

const API = "http://localhost:8000";


function LiveVideoPlayer() {
  const videoRef = useRef(null);

  useEffect(() => {
    const video = videoRef.current;
    const streamUrl = "http://localhost:8890/traffic/index.m3u8";

    if (!video) return;

    let hls;

    if (Hls.isSupported()) {
      hls = new Hls();
      hls.loadSource(streamUrl);
      hls.attachMedia(video);
    } else if (video.canPlayType("application/vnd.apple.mpegurl")) {
      video.src = streamUrl;
    }

    return () => {
      if (hls) hls.destroy();
    };
  }, []);

  return (
    <div className="panel live-video-panel">
      <div className="panel-heading">
        <div>
          <h3>Live Traffic Camera</h3>
          <p>Real-time vehicle monitoring</p>
        </div>
        <span className="panel-tag">LIVE</span>
      </div>

      <div className="video-container">
        <video
          ref={videoRef}
          controls
          autoPlay
          muted
          playsInline
        />
      </div>
    </div>
  );
}


function App() {
  const [analytics, setAnalytics] = useState(null);
  const [events, setEvents] = useState([]);
  const [error, setError] = useState("");

  async function loadDashboard() {
    try {
      const [analyticsResponse, eventsResponse] = await Promise.all([
        fetch(`${API}/api/analytics`),
        fetch(`${API}/api/events?limit=10`),
      ]);

      if (!analyticsResponse.ok || !eventsResponse.ok) {
        throw new Error("Could not load dashboard data.");
      }

      const analyticsData = await analyticsResponse.json();
      const eventsData = await eventsResponse.json();

      setAnalytics(analyticsData);
      setEvents(eventsData);
      setError("");
    } catch (err) {
      setError(err.message || "Unable to connect to the API.");
    }
  }

  useEffect(() => {
    loadDashboard();

    const interval = setInterval(loadDashboard, 3000);
    return () => clearInterval(interval);
  }, []);

  const chartData = analytics
    ? [
        {
          direction: "Upward",
          crossings: analytics.upward_crossings,
        },
        {
          direction: "Downward",
          crossings: analytics.downward_crossings,
        },
      ]
    : [];

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">V</span>
          <span>VehicleVision</span>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <div className="nav-item active">▦ Dashboard</div>
        <div className="nav-item">◷ Live Analytics</div>
        <div className="nav-item">▤ Vehicle Events</div>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot"></span>
            Analytics System
            <small>Monitoring</small>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">OVERVIEW</p>
            <h1>Vehicle Analytics</h1>
            <p className="subtitle">
              Real-time vehicle detection and traffic monitoring
            </p>
          </div>

          <div className="live-badge">
            <span className="status-dot"></span>
            LIVE MONITORING
          </div>
        </header>

        {error && <div className="error-banner">{error}</div>}

        <section className="metrics-grid">
          <div className="metric-card">
            <p>Total Unique Vehicles</p>
            <h2>{analytics?.total_unique_vehicles ?? "—"}</h2>
            <span>Across recorded sessions</span>
          </div>

          <div className="metric-card">
            <p>Upward Crossings</p>
            <h2>{analytics?.upward_crossings ?? "—"}</h2>
            <span>Vehicles moving upward</span>
          </div>

          <div className="metric-card">
            <p>Downward Crossings</p>
            <h2>{analytics?.downward_crossings ?? "—"}</h2>
            <span>Vehicles moving downward</span>
          </div>

          <div className="metric-card">
            <p>Recent Events</p>
            <h2>{events.length}</h2>
            <span>Latest database records</span>
          </div>
        </section>

         <LiveVideoPlayer />

        <section className="content-grid">
          <div className="panel chart-panel">
            <div className="panel-heading">
              <div>
                <h3>Traffic Direction</h3>
                <p>Vehicle crossing distribution</p>
              </div>
              <span className="panel-tag">ALL SESSIONS</span>
            </div>

            <div className="chart-area">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="direction" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar
                    dataKey="crossings"
                    fill="#4385f5"
                    radius={[6, 6, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="panel system-panel">
            <div className="panel-heading">
              <div>
                <h3>System Status</h3>
                <p>Pipeline components</p>
              </div>
            </div>

            <div className="component-row">
              <span>DeepStream Pipeline</span>
              <span className="component-status">Configured</span>
            </div>
            <div className="component-row">
              <span>Vehicle Tracker</span>
              <span className="component-status">NvDCF</span>
            </div>
            <div className="component-row">
              <span>PostgreSQL</span>
              <span className="component-status">Connected</span>
            </div>
            <div className="component-row">
              <span>Analytics API</span>
              <span className="component-status">Connected</span>
            </div>
          </div>
        </section>

        <section className="panel events-panel">
          <div className="panel-heading">
            <div>
              <h3>Recent Vehicle Events</h3>
              <p>Latest records stored in PostgreSQL</p>
            </div>
            <span className="panel-tag">AUTO REFRESH · 3 SEC</span>
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Event ID</th>
                  <th>Tracking ID</th>
                  <th>Line</th>
                  <th>Direction</th>
                  <th>Timestamp (IST)</th>
                </tr>
              </thead>

              <tbody>
                {events.map((event) => (
                  <tr key={event.event_id}>
                    <td>#{event.event_id}</td>
                    <td>{event.tracking_id}</td>
                    <td>{event.line_label}</td>
                    <td>
                      <span className="direction-badge">
                        {event.direction}
                      </span>
                    </td>
                    <td>
                      {new Date(event.event_timestamp).toLocaleString(
                        "en-IN",
                        { timeZone: "Asia/Kolkata" }
                      )}
                    </td>
                  </tr>
                ))}

                {events.length === 0 && (
                  <tr>
                    <td colSpan="5" className="empty-state">
                      No vehicle events available.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <footer>
          VehicleVision Analytics · Powered by NVIDIA DeepStream and
          PostgreSQL
        </footer>
      </main>
    </div>
  );
}

export default App;
