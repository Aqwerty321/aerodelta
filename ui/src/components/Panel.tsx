import type { ReactNode } from 'react';

interface Props {
  title?: string;
  right?: ReactNode;
  children: ReactNode;
  raised?: boolean;
  className?: string;
  bodyClass?: string;
  noBody?: boolean;
}

export default function Panel({ title, right, children, raised, className, bodyClass, noBody }: Props) {
  return (
    <div className={'panel' + (raised ? ' panel--raised' : '') + (className ? ' ' + className : '')}>
      {title && (
        <div className="panel__head">
          <span className="label">{title}</span>
          {right}
        </div>
      )}
      {noBody ? children : <div className={'panel__body' + (bodyClass ? ' ' + bodyClass : '')}>{children}</div>}
    </div>
  );
}
