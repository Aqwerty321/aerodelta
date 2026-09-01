import { useState } from 'react';
import './app.css';
import { useRun } from './lib/useRun';
import { scrubMarks } from './lib/charts';
import AmbientBackground from './components/AmbientBackground';
import TopBar from './components/TopBar';
import TabBar from './components/TabBar';
import type { TabId } from './components/TabBar';
import Transport from './components/Transport';
import ScenarioSelector from './components/ScenarioSelector';
import OverviewTab from './tabs/OverviewTab';
import TwinTab from './tabs/TwinTab';
import DiagnosticsTab from './tabs/DiagnosticsTab';
import PrognosticsTab from './tabs/PrognosticsTab';
import ReplayTab from './tabs/ReplayTab';
import ValidationTab from './tabs/ValidationTab';
import ThermalTab from './tabs/ThermalTab';
import EdgeTab from './tabs/EdgeTab';
import FleetTab from './tabs/FleetTab';
import ProfileDrawer from './components/ProfileDrawer';

export default function App() {
  const { data, index, fault, setFault, mode, setMode, liveStatus, profile, setProfile, cur, frame, setFrame, playing, setPlaying, speed, setSpeed, toggle, restart, n } = useRun();
  const [tab, setTab] = useState<TabId>('overview');
  const [profileOpen, setProfileOpen] = useState(false);

  if (!data || !cur || n < 2) {
    return (
      <div className="app">
        <AmbientBackground />
        <div style={{ margin: 'auto' }} className="label">
          {mode === 'live' && liveStatus === 'error' ? 'Live server offline · switch to Replay' : 'Loading telemetry…'}
        </div>
      </div>
    );
  }

  const props = { data, cur, frame };

  return (
    <div className="app">
      <AmbientBackground />
      <TopBar cur={cur} profile={profile} onOpenProfile={() => setProfileOpen(true)} />
      <TabBar tab={tab} setTab={setTab} right={<ScenarioSelector scenarios={index} fault={fault} setFault={setFault} />} />
      <div className="main">
        {tab === 'overview' && <OverviewTab {...props} />}
        {tab === 'twin' && <TwinTab {...props} />}
        {tab === 'diagnostics' && <DiagnosticsTab {...props} />}
        {tab === 'prognostics' && <PrognosticsTab {...props} />}
        {tab === 'replay' && <ReplayTab {...props} />}
        {tab === 'validation' && <ValidationTab />}
        {tab === 'thermal' && <ThermalTab {...props} />}
        {tab === 'edge' && <EdgeTab />}
        {tab === 'fleet' && <FleetTab />}
      </div>
      <Transport
        t={data.series.t}
        frame={frame}
        n={n}
        playing={playing}
        speed={speed}
        mode={mode}
        setMode={setMode}
        liveStatus={liveStatus}
        onToggle={toggle}
        onScrub={(f) => {
          setPlaying(false);
          setFrame(f);
        }}
        onSpeed={setSpeed}
        onRestart={restart}
        marks={scrubMarks(data.meta)}
      />
      <ProfileDrawer
        open={profileOpen}
        onClose={() => setProfileOpen(false)}
        active={profile}
        onApply={(p) => {
          setProfile(p);
          setProfileOpen(false);
        }}
        onReset={() => {
          setProfile(null);
          setProfileOpen(false);
        }}
      />
    </div>
  );
}
