import type { ScenarioInfo } from '../lib/types';

interface Props {
  scenarios: ScenarioInfo[] | null;
  fault: string;
  setFault: (f: string) => void;
}

const SHORT: Record<string, string> = {
  cooling_degradation: 'Cooling',
  injector_restriction: 'Injector',
  lubrication_degradation: 'Lube',
  cylinder_misfire: 'Misfire',
  sensor_drift: 'Sensor',
  novel_fault: 'Unknown',
};

export default function ScenarioSelector({ scenarios, fault, setFault }: Props) {
  if (!scenarios) return null;
  return (
    <div className="scenarios-sel">
      <span className="label">Scenario</span>
      <div className="seg">
        {scenarios.map((sc) => (
          <button
            key={sc.id}
            className={'seg__btn' + (sc.id === fault ? ' seg__btn--on' : '')}
            onClick={() => setFault(sc.id)}
            title={sc.label}
          >
            {SHORT[sc.id] ?? sc.label}
          </button>
        ))}
      </div>
    </div>
  );
}
