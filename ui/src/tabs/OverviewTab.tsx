import type { Phase, RunData } from '../lib/types';
import type { Cur } from '../lib/useRun';
import { mmss, phaseTone, toneVar } from '../lib/format';
import { C, domChannel, evMarks } from '../lib/charts';
import Panel from '../components/Panel';
import Metric from '../components/Metric';
import Gauge from '../components/Gauge';
import LineChart from '../components/LineChart';
import { StatusDot } from '../components/Status';
import DecryptedText from '../reactbits/DecryptedText/DecryptedText';

export interface TabProps {
  data: RunData;
  cur: Cur;
  frame: number;
}

const healthTone = (h: number) => (h > 60 ? C.iso : h > 30 ? C.detect : C.redline);

function desc(data: RunData, phase: Phase): string {
  if (phase === 'nominal')
    return 'Twin synchronised. Whitened innovation within bounds across altitude and throttle — no physics-inconsistent deviation.';
  if (phase === 'anomaly')
    return 'Persistent deviation from the healthy twin. Cause under isolation.';
  return `${data.meta.label} isolated from its physical signature. ${
    data.meta.eligible
      ? 'Remaining mission weighed against the health margin.'
      : 'Event fault — inspect before continued operation.'
  }`;
}

function EventLog({ data }: { data: RunData }) {
  const t0 = data.series.t[0];
  const m = data.meta;
  const rows = [
    { t: m.detect_t, label: 'Anomaly detected', tone: C.detect },
    { t: m.iso_t, label: `Isolated · ${m.label.toLowerCase()}`, tone: C.iso },
    { t: m.eval_t, label: 'RUL checkpoint', tone: C.evalC },
    { t: m.redline_t, label: 'Redline exceedance', tone: C.redline },
  ].filter((r) => r.t != null);
  return (
    <div>
      {rows.map((r, i) => (
        <div className="evrow" key={i}>
          <StatusDot tone="neutral" />
          <span className="evrow__t" style={{ color: r.tone }}>
            {mmss((r.t as number) - t0)}
          </span>
          <span className="evrow__txt">{r.label}</span>
        </div>
      ))}
    </div>
  );
}

function PipelineStrip({ phase, eligible }: { phase: Phase; eligible: boolean }) {
  const stages = ['Synchronise', 'Detect', 'Diagnose', 'Prognose'];
  const reached = phase === 'nominal' ? 1 : phase === 'anomaly' ? 2 : eligible ? 4 : 3;
  return (
    <div className="pipe" style={{ marginBottom: 14 }}>
      {stages.map((st, i) => (
        <div
          key={st}
          className={'pipe__stage' + (i < reached - 1 ? ' pipe__stage--done' : i === reached - 1 ? ' pipe__stage--on' : '')}
        >
          <span className="pipe__idx">{String(i + 1).padStart(2, '0')}</span>
          <span className="pipe__name">{st}</span>
          <span className="pipe__bar" />
        </div>
      ))}
    </div>
  );
}

export default function OverviewTab({ data, cur, frame }: TabProps) {
  const s = data.series;
  const tone = phaseTone(cur.phase);
  const dom = domChannel(data);
  const d = data.meta.dominant;
  const margin = data.meta.rul?.mission_margin;

  return (
    <div className="page scroll-y">
      <PipelineStrip phase={cur.phase} eligible={data.meta.eligible} />
      <div className="row row--sidebar" style={{ marginBottom: 14 }}>
        <div className="stack">
          <Panel raised>
            <div className="verdict">
              <div className="verdict__label">
                <StatusDot tone={tone} live />
                <span className="label">Mission advisory</span>
              </div>
              <DecryptedText
                key={cur.phase + data.meta.fault}
                text={cur.advisory}
                className="verdict__advisory"
                parentClassName="verdict__advisory"
                animateOn="view"
                sequential
                speed={38}
                maxIterations={14}
                characters="ABCDEFGHIJKLMNOPQRSTUVWXYZ·/-"
                style={{ color: toneVar(tone) }}
              />
              <p className="verdict__desc">{desc(data, cur.phase)}</p>
            </div>
          </Panel>

          <Panel title={`${dom.label} · observed vs healthy twin`} right={<Legend color={dom.color} />}>
            <LineChart
              t={s.t}
              cur={frame}
              height={232}
              unit={dom.unit}
              series={[
                { key: 'obs', label: 'observed', color: dom.color, values: dom.obs, width: 1.6 },
                { key: 'mir', label: 'healthy twin', color: C.mirror, values: dom.mirror, width: 1.6 },
              ]}
              hlines={d === 'cht' ? [{ y: dom.redline, color: C.redline, label: `REDLINE ${dom.redline}°C` }] : []}
              markers={evMarks(data.meta)}
            />
          </Panel>
        </div>

        <div className="stack">
          <Panel title="Engine health">
            <div style={{ display: 'flex', justifyContent: 'center', padding: '6px 0 2px' }}>
              <Gauge value={cur.health} tone={healthTone(cur.health)} suffix="index" />
            </div>
          </Panel>
          <Panel title="Mission margin">
            <div className="stack" style={{ gap: 10 }}>
              <MarginRow label="Continue" ok={data.meta.eligible ? margin === 1 : cur.phase === 'nominal'} />
              <MarginRow label="Return to base" ok />
            </div>
          </Panel>
          <Panel title="Event log">
            <EventLog data={data} />
          </Panel>
        </div>
      </div>

      <div className="grid grid--metrics">
        <Metric label="RPM" value={cur.rpm} unit="rpm" />
        <Metric label="CHT" value={cur.cht_obs} unit="°C" tone={d === 'cht' ? tone : undefined} />
        <Metric label="EGT" value={cur.egt} unit="°C" tone={d === 'egt' ? tone : undefined} />
        <Metric label="Oil temp" value={cur.oil_temp} unit="°C" decimals={1} tone={d === 'oil' ? tone : undefined} />
        <Metric label="Oil press" value={cur.oil_press} unit="bar" decimals={2} />
        <Metric label="Health idx" value={cur.health_idx} decimals={2} sub={`true ${cur.health_true.toFixed(2)}`} />
      </div>
    </div>
  );
}

function Legend({ color }: { color: string }) {
  return (
    <div className="chart__legend">
      <span className="legend-item">
        <span className="legend-swatch" style={{ background: color }} /> observed
      </span>
      <span className="legend-item">
        <span className="legend-swatch" style={{ background: C.mirror }} /> healthy twin
      </span>
    </div>
  );
}

function MarginRow({ label, ok }: { label: string; ok?: boolean }) {
  const color = ok ? C.iso : C.redline;
  return (
    <div className="between">
      <span className="dim" style={{ fontSize: 13 }}>
        {label}
      </span>
      <span className="pill" style={{ color, borderColor: 'var(--line-strong)' }}>
        <span className="dot" style={{ background: color }} />
        {ok ? 'GO' : 'NO-GO'}
      </span>
    </div>
  );
}
