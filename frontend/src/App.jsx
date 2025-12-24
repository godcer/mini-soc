import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import { Shield, AlertTriangle, Activity, CheckCircle, Search, FileText, Globe, BarChart2, Radio, PlayCircle, X, Terminal } from 'lucide-react'
import { format } from 'date-fns'
import Analytics from './components/Analytics'
import ThreatMap from './components/ThreatMap'
import { generatePDFReport } from './utils/pdfGenerator'

// Simple beep sound as Data URI to avoid file dependencies
const ALERT_SOUND = "data:audio/wav;base64,UklGRl9vT1BXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YU"; // Placeholder short blip

function App() {
  const [activeTab, setActiveTab] = useState('alerts')
  const [stats, setStats] = useState({ total_events: 0, open_alerts: 0 })
  const [alerts, setAlerts] = useState([])
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedAlert, setSelectedAlert] = useState(null)

  // Ref to track previous alert count for sound trigger
  const prevAlertCount = useRef(0)

  // Fetch initial data
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, alertsRes, eventsRes] = await Promise.all([
          axios.get('/api/stats'),
          axios.get('/api/alerts'),
          axios.get('/api/events')
        ])

        setStats(statsRes.data)
        setAlerts(alertsRes.data)
        setEvents(eventsRes.data)
        setLoading(false)

        // Sound Trigger Logic
        if (alertsRes.data.length > prevAlertCount.current) {
          // New alert arrived!
          // const audio = new Audio(ALERT_SOUND); // Uncomment to enable actual sound if URI provided
          // audio.play().catch(e => console.log("Audio play blocked", e));
        }
        prevAlertCount.current = alertsRes.data.length

      } catch (error) {
        console.error("Failed to fetch data", error)
        setLoading(false)
      }
    }
    fetchData()
    const interval = setInterval(fetchData, 2000) // Fast poll for live feel
    return () => clearInterval(interval)
  }, [])

  const resolveAlert = async (id, e) => {
    if (e) e.stopPropagation(); // Check if e exists before accessing proerties
    try {
      await axios.put(`/api/alerts/${id}?status=RESOLVED`)
      setAlerts(alerts.map(a => a.id === id ? { ...a, status: 'RESOLVED' } : a))
      if (selectedAlert?.id === id) setSelectedAlert(null)
    } catch (err) {
      console.error(err)
    }
  }

  // Filter alerts based on search
  const filteredAlerts = alerts.filter(a =>
    a.source_ip?.includes(searchQuery) ||
    a.rule_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    a.description.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="min-h-screen font-sans selection:bg-cyber-primary selection:text-black bg-cyber-dark">

      {/* Detail Modal */}
      {selectedAlert && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 backdrop-blur-sm p-4 animate-in fade-in duration-200">
          <div className="glass-panel w-full max-w-2xl rounded-2xl shadow-2xl overflow-hidden border border-cyber-primary/30">
            <div className="bg-[#0A0C10] p-4 border-b border-white/10 flex justify-between items-center">
              <h3 className="text-cyber-primary font-mono text-lg flex items-center gap-2">
                <AlertTriangle size={18} /> INCIDENT #{selectedAlert.id.substring(0, 8)}
              </h3>
              <button onClick={() => setSelectedAlert(null)} className="text-slate-400 hover:text-white transition-colors">
                <X size={20} />
              </button>
            </div>
            <div className="p-6 space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs uppercase tracking-widest text-slate-500">Severity</label>
                  <p className={`font-bold ${selectedAlert.severity === 'CRITICAL' ? 'text-cyber-danger' : 'text-cyber-primary'}`}>
                    {selectedAlert.severity}
                  </p>
                </div>
                <div>
                  <label className="text-xs uppercase tracking-widest text-slate-500">Status</label>
                  <p className="text-slate-200">{selectedAlert.status}</p>
                </div>
                <div className="col-span-2">
                  <label className="text-xs uppercase tracking-widest text-slate-500">Rule</label>
                  <p className="text-slate-200 font-mono text-sm">{selectedAlert.rule_name}</p>
                </div>
                <div className="col-span-2">
                  <label className="text-xs uppercase tracking-widest text-slate-500">Description</label>
                  <p className="text-slate-200">{selectedAlert.description}</p>
                </div>
              </div>

              <div className="bg-black/50 p-4 rounded border border-white/5 font-mono text-xs text-slate-400 overflow-x-auto">
                <div className="flex items-center gap-2 text-cyber-secondary mb-2 border-b border-white/5 pb-1">
                  <Terminal size={12} /> RAW EVIDENCE
                </div>
                <p>SOURCE_IP: {selectedAlert.source_ip || 'UNKNOWN'}</p>
                <p>TIMESTAMP: {selectedAlert.timestamp}</p>
                <p>RULE_ID: {selectedAlert.rule_id}</p>
                <p className="mt-2 text-cyber-warning">Suggestion: Check logs from {selectedAlert.source_ip} for patterns.</p>
              </div>

              <div className="flex justify-end gap-3 pt-4">
                <button onClick={() => setSelectedAlert(null)} className="px-4 py-2 rounded text-sm text-slate-400 hover:text-white transition-colors">Close</button>
                {selectedAlert.status !== 'RESOLVED' && (
                  <button
                    onClick={(e) => resolveAlert(selectedAlert.id, e)}
                    className="bg-cyber-primary text-black font-bold px-6 py-2 rounded hover:bg-white hover:shadow-glow-primary transition-all"
                  >
                    RESOLVE INCIDENT
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Glass Header */}
      <header className="fixed top-0 left-0 right-0 z-50 glass-panel border-b-0 border-white/5 px-6 py-4 flex items-center justify-between backdrop-blur-2xl">
        <div className="flex items-center gap-4">
          <div className="relative">
            <Shield className="text-cyber-primary w-8 h-8 drop-shadow-[0_0_8px_rgba(0,240,255,0.5)]" />
            <div className="absolute inset-0 bg-cyber-primary blur-xl opacity-20"></div>
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-wider text-slate-100 uppercase font-mono">
              Mini <span className="text-cyber-primary">SOC</span> Platform
            </h1>
            <div className="flex items-center gap-2 text-[10px] text-slate-400 uppercase tracking-widest">
              <span className="w-2 h-2 rounded-full bg-cyber-success animate-pulse"></span>
              System Operational
            </div>
          </div>
        </div>

        <div className="flex gap-3">
          <SimulationButton
            type="brute_force"
            label="Simulate Brute Force"
            color="border-cyber-danger text-cyber-danger hover:bg-cyber-danger/10"
          />
          <SimulationButton
            type="web_scan"
            label="Simulate Web Scan"
            color="border-cyber-warning text-cyber-warning hover:bg-cyber-warning/10"
          />
        </div>
      </header>

      {/* Main Content Spacer for Fixed Header */}
      <div className="h-24"></div>

      <main className="p-4 md:p-8 max-w-7xl mx-auto space-y-8">

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <StatCard
            icon={<Activity />}
            label="Total Events"
            value={stats.total_events}
            trend="+12%"
            color="text-cyber-primary"
            glow="shadow-glow-primary"
          />
          <StatCard
            icon={<AlertTriangle />}
            label="Active Threats"
            value={stats.open_alerts}
            trend="CRITICAL"
            color="text-cyber-danger"
            glow="shadow-glow-danger"
          />
          <StatCard
            icon={<CheckCircle />}
            label="System Health"
            value="98.4%"
            trend="STABLE"
            color="text-cyber-success"
          />
        </div>

        {/* Navigation Tabs */}
        <div className="flex flex-wrap gap-2 border-b border-white/10 pb-1">
          <TabButton id="alerts" label="Alerts Console" icon={<AlertTriangle size={16} />} active={activeTab} set={setActiveTab} />
          <TabButton id="live" label="Live Stream" icon={<Activity size={16} />} active={activeTab} set={setActiveTab} />
          <TabButton id="analytics" label="Intelligence" icon={<BarChart2 size={16} />} active={activeTab} set={setActiveTab} />
          <TabButton id="map" label="Global Threat Map" icon={<Globe size={16} />} active={activeTab} set={setActiveTab} />
        </div>

        {/* Views Container */}
        <div className="min-h-[600px] animate-in fade-in slide-in-from-bottom-4 duration-500">
          {activeTab === 'alerts' && (
            <div className="space-y-4">
              <div className="flex flex-col md:flex-row justify-between gap-4">
                {/* Search Bar */}
                <div className="relative w-full max-w-md">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" size={16} />
                  <input
                    type="text"
                    placeholder="Search alerts by IP, Rule, or ID..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="w-full bg-slate-900/50 border border-white/10 rounded pl-10 pr-4 py-2 text-sm text-slate-200 placeholder:text-slate-600 focus:outline-none focus:border-cyber-primary/50 transition-colors"
                  />
                </div>

                <button
                  onClick={() => generatePDFReport(filteredAlerts)}
                  className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 border border-white/10 px-4 py-2 rounded text-sm text-slate-300 transition-all hover:text-white hover:border-white/30"
                >
                  <FileText size={16} /> Generate Report
                </button>
              </div>
              <AlertsTable alerts={filteredAlerts} onResolve={resolveAlert} onSelect={setSelectedAlert} />
            </div>
          )}

          {activeTab === 'live' && <EventsLog events={events} />}
          {activeTab === 'analytics' && <Analytics />}
          {activeTab === 'map' && <ThreatMap />}
        </div>

      </main>
    </div>
  )
}

function SimulationButton({ type, label, color }) {
  const [loading, setLoading] = useState(false);

  const handleClick = () => {
    setLoading(true);
    axios.post('/api/simulate', { type }).catch(console.error).finally(() => {
      setTimeout(() => setLoading(false), 1000);
    });
  }

  return (
    <button
      onClick={handleClick}
      disabled={loading}
      className={`flex items-center gap-2 px-4 py-2 rounded border transition-all uppercase text-[10px] font-bold tracking-widest ${color} ${loading ? 'opacity-50 cursor-not-allowed' : ''}`}
    >
      {loading ? <Activity size={12} className="animate-spin" /> : <PlayCircle size={12} />}
      {label}
    </button>
  )
}

function TabButton({ id, label, icon, active, set }) {
  const isActive = active === id
  return (
    <button
      onClick={() => set(id)}
      className={`flex items-center gap-2 px-6 py-3 rounded-t-lg transition-all relative overflow-hidden group ${isActive
        ? 'text-cyber-primary bg-white/5 border-b-2 border-cyber-primary'
        : 'text-slate-500 hover:text-slate-300 hover:bg-white/5'
        }`}
    >
      <span className="relative z-10 flex items-center gap-2 text-sm font-medium tracking-wide">
        {icon} {label}
      </span>
      {isActive && <div className="absolute inset-0 bg-cyber-primary/5"></div>}
    </button>
  )
}

function StatCard({ icon, label, value, color, trend, glow = '' }) {
  return (
    <div className={`glass-panel p-6 rounded-2xl relative overflow-hidden group transition-all hover:-translate-y-1 hover:border-white/20 ${glow}`}>
      <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity scale-150">
        {icon}
      </div>
      <div>
        <p className="text-slate-500 text-xs font-mono uppercase tracking-widest mb-2">{label}</p>
        <div className="flex items-baseline gap-3">
          <p className="text-4xl font-bold text-white font-mono">{value}</p>
          {trend && <span className={`text-xs font-bold px-2 py-0.5 rounded ${color === 'text-cyber-danger' ? 'bg-cyber-danger/10 text-cyber-danger' : 'bg-cyber-success/10 text-cyber-success'}`}>{trend}</span>}
        </div>
      </div>
      <div className={`absolute bottom-0 left-0 h-1 w-full bg-gradient-to-r from-transparent via-${color.replace('text-', '')} to-transparent opacity-50`}></div>
    </div>
  )
}

function AlertsTable({ alerts, onResolve, onSelect }) {
  if (alerts.length === 0) return (
    <div className="glass-panel rounded-xl p-20 text-center flex flex-col items-center justify-center text-slate-500 gap-4">
      <CheckCircle size={48} className="text-cyber-success opacity-20" />
      <p className="text-lg font-light">All Systems Secure</p>
    </div>
  )

  return (
    <div className="glass-panel rounded-xl overflow-hidden border border-white/5">
      <table className="w-full text-left border-collapse">
        <thead className="bg-[#0A0C10] text-slate-500 text-xs uppercase tracking-wider font-mono">
          <tr>
            <th className="p-4 font-normal">Severity</th>
            <th className="p-4 font-normal">Timestamp</th>
            <th className="p-4 font-normal">Rule ID</th>
            <th className="p-4 font-normal">Description</th>
            <th className="p-4 font-normal">Status</th>
            <th className="p-4 font-normal text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-white/5">
          {alerts.map(alert => (
            <tr
              key={alert.id}
              className="hover:bg-white/5 transition-colors group cursor-pointer"
              onClick={() => onSelect(alert)}
            >
              <td className="p-4">
                <span className={`inline-flex items-center gap-2 px-2.5 py-1 rounded text-[10px] font-bold tracking-wide uppercase border ${alert.severity === 'CRITICAL' ? 'bg-cyber-danger/10 text-cyber-danger border-cyber-danger/20 shadow-[0_0_10px_rgba(255,46,99,0.2)]' :
                  alert.severity === 'HIGH' ? 'bg-orange-500/10 text-orange-400 border-orange-500/20' :
                    'bg-cyber-primary/10 text-cyber-primary border-cyber-primary/20'
                  }`}>
                  <span className={`w-1.5 h-1.5 rounded-full ${alert.severity === 'CRITICAL' ? 'bg-cyber-danger animate-pulse' : 'bg-current'
                    }`}></span>
                  {alert.severity}
                </span>
              </td>
              <td className="p-4 text-slate-400 font-mono text-xs">
                {format(new Date(alert.timestamp), 'HH:mm:ss')}
              </td>
              <td className="p-4 text-slate-300 font-medium font-mono text-xs">{alert.rule_name}</td>
              <td className="p-4 text-slate-400 text-sm max-w-sm truncate group-hover:whitespace-normal group-hover:text-slate-200 transition-all">
                {alert.description}
              </td>
              <td className="p-4">
                <span className={`text-[10px] uppercase font-bold tracking-widest ${['NEW', 'OPEN'].includes(alert.status) ? 'text-cyber-success' : 'text-slate-500'}`}>
                  {alert.status}
                </span>
              </td>
              <td className="p-4 text-right">
                {alert.status !== 'RESOLVED' && (
                  <button
                    onClick={(e) => onResolve(alert.id, e)}
                    className="text-xs bg-slate-800 hover:bg-cyber-success hover:text-black hover:shadow-[0_0_15px_rgba(0,255,157,0.4)] px-4 py-1.5 rounded transition-all duration-300"
                  >
                    Resolve
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function EventsLog({ events }) {
  return (
    <div className="glass-panel rounded-xl p-4 h-[600px] overflow-y-auto font-mono text-xs space-y-1">
      {events.map((e, index) => (
        <div key={e.id} className="flex gap-4 p-2 rounded hover:bg-white/5 border-l-2 border-transparent hover:border-cyber-primary transition-all">
          <span className="text-slate-600 shrink-0 select-none text-[10px] pt-0.5">
            {format(new Date(e.timestamp), 'HH:mm:ss.SSS')}
          </span>
          <span className={`shrink-0 w-24 font-bold ${e.event_type.includes('SSH') ? 'text-cyber-secondary' :
            e.event_type.includes('WEB') ? 'text-cyber-warning' : 'text-slate-400'
            }`}>
            {e.event_type}
          </span>
          <span className="text-slate-300 break-all">{e.raw_content}</span>
        </div>
      ))}
      {events.length === 0 && <div className="text-slate-600 italic text-center py-10">Waiting for data stream...</div>}
    </div>
  )
}

export default App
