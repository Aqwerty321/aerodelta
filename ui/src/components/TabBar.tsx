import type { ReactNode } from 'react';

export type TabId = 'overview' | 'twin' | 'diagnostics' | 'prognostics' | 'replay' | 'validation' | 'thermal' | 'edge' | 'fleet';

export const TABS: { id: TabId; label: string }[] = [
  { id: 'overview', label: 'Overview' },
  { id: 'twin', label: 'Twin' },
  { id: 'diagnostics', label: 'Diagnostics' },
  { id: 'prognostics', label: 'Prognostics' },
  { id: 'replay', label: 'Replay' },
  { id: 'validation', label: 'Validation' },
  { id: 'thermal', label: 'Thermal' },
  { id: 'edge', label: 'Edge' },
  { id: 'fleet', label: 'Fleet' },
];

export default function TabBar({ tab, setTab, right }: { tab: TabId; setTab: (t: TabId) => void; right?: ReactNode }) {
  return (
    <nav className="tabbar">
      {TABS.map((tb, i) => (
        <button
          key={tb.id}
          className={'tab' + (tab === tb.id ? ' tab--on' : '')}
          onClick={() => setTab(tb.id)}
        >
          <span className="tab__idx">{String(i + 1).padStart(2, '0')}</span>
          {tb.label}
        </button>
      ))}
      <div style={{ flex: 1 }} />
      {right}
    </nav>
  );
}
