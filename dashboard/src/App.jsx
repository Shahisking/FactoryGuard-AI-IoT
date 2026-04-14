import React, { useState, useEffect } from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area 
} from 'recharts';
import { 
  Activity, AlertTriangle, Cpu, Gauge, LayoutDashboard, Settings, Wrench, Terminal, RefreshCcw, Zap
} from 'lucide-react';
import axios from 'axios';

const API_BASE = 'http://localhost:5000';

function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [telemetry, setTelemetry] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isLive, setIsLive] = useState(true);
  const [predictorData, setPredictorData] = useState({
    Type: 'L',
    air_temp: 298.1,
    process_temp: 308.6,
    rotational_speed: 1551,
    torque: 42.8,
    tool_wear: 0
  });
  const [predictionResult, setPredictionResult] = useState(null);

  // Fetch telemetry history
  const fetchData = async () => {
    try {
      const response = await axios.get(`${API_BASE}/history`);
      setTelemetry(response.data);
      setLoading(false);
    } catch (err) {
      console.error("API Error:", err);
    }
  };

  useEffect(() => {
    fetchData();
    let interval;
    if (isLive) {
      interval = setInterval(fetchData, 3000);
    }
    return () => clearInterval(interval);
  }, [isLive]);

  const handlePredict = async (e) => {
    e.preventDefault();
    try {
      const resp = await axios.post(`${API_BASE}/predict`, predictorData);
      setPredictionResult(resp.data);
    } catch (err) {
      console.error("Prediction Error:", err);
    }
  };

  const getRiskColor = (prob) => {
    const p = parseFloat(prob);
    if (p < 0.2) return 'var(--primary)';
    if (p < 0.6) return 'var(--secondary)';
    return 'var(--error)';
  };

  return (
    <div className="app-container" style={{ display: 'flex', height: '100vh' }}>
      {/* Sidebar */}
      <aside className="sidebar glass-card" style={{ width: '260px', borderRadius: 0, borderTop: 0, borderBottom: 0, borderLeft: 0 }}>
        <div style={{ padding: '2rem 0', textAlign: 'center' }}>
          <h2 style={{ fontSize: '1.2rem', color: 'var(--primary)', letterSpacing: '2px' }} className="cyan-glow">FACTORY_GUARD</h2>
          <p style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>AI PREDICTIVE SYSTEM</p>
        </div>
        
        <nav style={{ marginTop: '2rem' }}>
          {[
            { id: 'overview', icon: LayoutDashboard, label: 'Live Dashboard' },
            { id: 'predictor', icon: Zap, label: 'AI Predictor' },
            { id: 'analytics', icon: Activity, label: 'Analytics' },
            { id: 'settings', icon: Settings, label: 'System Config' }
          ].map(item => (
            <button 
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              style={{
                display: 'flex', alignItems: 'center', width: '100%', padding: '1rem 1.5rem',
                background: activeTab === item.id ? 'rgba(0, 229, 255, 0.1)' : 'transparent',
                border: 'none', color: activeTab === item.id ? 'var(--primary)' : 'var(--text-dim)',
                cursor: 'pointer', borderRight: activeTab === item.id ? '2px solid var(--primary)' : 'none',
                transition: '0.2s'
              }}
            >
              {item.icon && <item.icon size={18} style={{ marginRight: '1rem' }} />}
              <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>{item.label}</span>
            </button>
          ))}
        </nav>

        <div style={{ position: 'absolute', bottom: '2rem', left: '1.5rem', right: '1.5rem' }}>
          <div className="glass-card" style={{ padding: '1rem', fontSize: '0.8rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
              <span>System Health</span>
              <span style={{ color: 'var(--primary)' }}>98%</span>
            </div>
            <div style={{ width: '100%', height: '4px', background: '#333', borderRadius: '4px' }}>
              <div style={{ width: '98%', height: '100%', background: 'var(--primary)', borderRadius: '4px' }}></div>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main style={{ flex: 1, padding: '2rem', overflowY: 'auto' }}>
        <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
          <div>
            <h1 style={{ fontSize: '2rem' }}>{activeTab === 'overview' ? 'Operational Overview' : 'AI Prediction Center'}</h1>
            <p style={{ color: 'var(--text-dim)' }}>Machine Instance: <span style={{ color: 'var(--primary)' }}>#M14860</span></p>
          </div>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <button 
              onClick={() => setIsLive(!isLive)}
              className="glass-card" 
              style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.5rem 1rem', cursor: 'pointer' }}
            >
              <RefreshCcw size={14} className={isLive ? 'status-pulse' : ''} color={isLive ? 'var(--primary)' : 'var(--text-dim)'} />
              {isLive ? 'LIVE STREAM' : 'PAUSED'}
            </button>
            <div className="glass-card" style={{ padding: '0.5rem 1rem' }}>
              {new Date().toLocaleTimeString()}
            </div>
          </div>
        </header>

        {activeTab === 'overview' && (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1.5rem' }}>
            {/* Metric Cards */}
            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <span style={{ color: 'var(--text-dim)', fontSize: '0.8rem' }}>FAILURE RISK</span>
                <AlertTriangle size={18} color="var(--secondary)" />
              </div>
              <p style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--secondary)' }}>7.2%</p>
              <p style={{ fontSize: '0.7rem', color: 'var(--text-dim)', marginTop: '0.5rem' }}>↓ 1.4% from last hour</p>
            </div>
            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <span style={{ color: 'var(--text-dim)', fontSize: '0.8rem' }}>ROTATIONAL SPEED</span>
                <Gauge size={18} color="var(--primary)" />
              </div>
              <p style={{ fontSize: '2rem', fontWeight: 700 }}>1,551 <span style={{ fontSize: '0.8rem' }}>RPM</span></p>
              <p style={{ fontSize: '0.7rem', color: 'var(--primary)', marginTop: '0.5rem' }}>STABLE</p>
            </div>
            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <span style={{ color: 'var(--text-dim)', fontSize: '0.8rem' }}>PROCESS TEMP</span>
                <Activity size={18} color="var(--primary)" />
              </div>
              <p style={{ fontSize: '2rem', fontWeight: 700 }}>308.6 <span style={{ fontSize: '0.8rem' }}>K</span></p>
              <p style={{ fontSize: '0.7rem', color: 'var(--text-dim)', marginTop: '0.5rem' }}>NOMINAL</p>
            </div>
            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <span style={{ color: 'var(--text-dim)', fontSize: '0.8rem' }}>TOOL WEAR</span>
                <Wrench size={18} color="var(--error)" />
              </div>
              <p style={{ fontSize: '2rem', fontWeight: 700 }}>48 <span style={{ fontSize: '0.8rem' }}>MIN</span></p>
              <div style={{ width: '100%', height: '4px', background: '#333', borderRadius: '4px', marginTop: '1rem' }}>
                <div style={{ width: '48%', height: '100%', background: 'var(--error)', borderRadius: '4px' }}></div>
              </div>
            </div>

            {/* Charts Area */}
            <div className="glass-card" style={{ gridColumn: 'span 3', minHeight: '400px' }}>
              <h3 style={{ marginBottom: '1.5rem' }}>Sensor Telemetry History</h3>
              <div style={{ height: '320px', width: '100%' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={telemetry}>
                    <defs>
                      <linearGradient id="colorTemp" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="var(--primary)" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#222" vertical={false} />
                    <XAxis dataKey="index" hide />
                    <YAxis stroke="#555" fontSize={10} />
                    <Tooltip 
                      contentStyle={{ background: '#111', border: '1px solid #333', borderRadius: '8px' }}
                      itemStyle={{ color: 'var(--primary)' }}
                    />
                    <Area type="monotone" dataKey="torque" stroke="var(--primary)" fillOpacity={1} fill="url(#colorTemp)" />
                    <Area type="monotone" dataKey="air_temp" stroke="#fabd00" strokeDasharray="5 5" fill="none" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Sidebar Alerts */}
            <div className="glass-card" style={{ gridColumn: 'span 1' }}>
              <h3 style={{ marginBottom: '1rem', fontSize: '1rem' }}>Recent Alerts</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {[
                  { time: '14:22', msg: 'Bearing Vibration Shift', status: 'WARN' },
                  { time: '13:05', msg: 'Tool Wear Threshold', status: 'INFO' },
                  { time: '12:40', msg: 'Power Surge Detected', status: 'CRIT' }
                ].map((alert, i) => (
                  <div key={i} style={{ padding: '0.8rem', background: 'rgba(255,255,255,0.03)', borderRadius: '8px', borderLeft: `3px solid ${alert.status === 'CRIT' ? 'var(--error)' : 'var(--secondary)'}` }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: 'var(--text-dim)', marginBottom: '0.2rem' }}>
                      <span>{alert.time}</span>
                      <span>{alert.status}</span>
                    </div>
                    <p style={{ fontSize: '0.85rem' }}>{alert.msg}</p>
                  </div>
                ))}
              </div>
              <button style={{ width: '100%', marginTop: '1.5rem', background: 'transparent', border: '1px solid #333', color: 'var(--text-main)', padding: '0.5rem', borderRadius: '6px', cursor: 'pointer' }}>View All Logs</button>
            </div>
          </div>
        )}

        {activeTab === 'predictor' && (
          <div style={{ maxWidth: '800px', margin: '0 auto' }}>
            <div className="glass-card" style={{ marginBottom: '2rem' }}>
              <h3 style={{ marginBottom: '1.5rem' }}>Input Sensor Parameters</h3>
              <form onSubmit={handlePredict} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-dim)', marginBottom: '0.5rem' }}>Machine Type</label>
                  <select 
                    value={predictorData.Type}
                    onChange={e => setPredictorData({...predictorData, Type: e.target.value})}
                    style={{ width: '100%', padding: '0.8rem', background: '#1a1c1f', border: '1px solid #333', color: 'var(--text-main)', borderRadius: '8px' }}
                  >
                    <option value="L">L (Low Productivity)</option>
                    <option value="M">M (Medium Quality)</option>
                    <option value="H">H (High Production)</option>
                  </select>
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-dim)', marginBottom: '0.5rem' }}>Air Temp [K]</label>
                  <input 
                    type="number" step="0.1"
                    value={predictorData.air_temp}
                    onChange={e => setPredictorData({...predictorData, air_temp: parseFloat(e.target.value)})}
                    style={{ width: '100%', padding: '0.8rem', background: '#1a1c1f', border: '1px solid #333', color: 'var(--text-main)', borderRadius: '8px' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-dim)', marginBottom: '0.5rem' }}>Rotational Speed [RPM]</label>
                  <input 
                    type="number"
                    value={predictorData.rotational_speed}
                    onChange={e => setPredictorData({...predictorData, rotational_speed: parseInt(e.target.value)})}
                    style={{ width: '100%', padding: '0.8rem', background: '#1a1c1f', border: '1px solid #333', color: 'var(--text-main)', borderRadius: '8px' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-dim)', marginBottom: '0.5rem' }}>Torque [Nm]</label>
                  <input 
                    type="number" step="0.1"
                    value={predictorData.torque}
                    onChange={e => setPredictorData({...predictorData, torque: parseFloat(e.target.value)})}
                    style={{ width: '100%', padding: '0.8rem', background: '#1a1c1f', border: '1px solid #333', color: 'var(--text-main)', borderRadius: '8px' }}
                  />
                </div>
                <button 
                  type="submit" 
                  style={{ gridColumn: 'span 2', padding: '1rem', background: 'var(--primary)', color: '#000', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}
                >
                  <Cpu size={18} /> RUN AI DIAGNOSTICS
                </button>
              </form>
            </div>

            {predictionResult && (
              <div className="glass-card" style={{ borderLeft: `6px solid ${getRiskColor(predictionResult.failure_probability)}` }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h2 style={{ color: getRiskColor(predictionResult.failure_probability) }}>
                      {predictionResult.failure_prediction === 1 ? 'PROBABLE FAILURE' : 'SYSTEM NOMINAL'}
                    </h2>
                    <p style={{ marginTop: '0.5rem' }}>
                      Model calculated a <strong>{(parseFloat(predictionResult.failure_probability) * 100).toFixed(2)}%</strong> probability of machine failure under these conditions.
                    </p>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <p style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>LATENCY</p>
                    <p style={{ fontStyle: 'italic' }}>{predictionResult.latency_ms} ms</p>
                  </div>
                </div>
                {predictionResult.failure_prediction === 1 && (
                  <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'rgba(255, 180, 171, 0.1)', borderRadius: '8px' }}>
                    <p style={{ color: 'var(--error)', fontSize: '0.9rem' }}>
                      <strong>Recommended Action:</strong> Immediate inspection of tool wear and torque calibration required. Consider reducing RPM by 15%.
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
