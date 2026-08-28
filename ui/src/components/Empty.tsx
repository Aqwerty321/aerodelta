export default function Empty({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="page empty">
      <div className="empty__inner">
        <span className="empty__ring" />
        <span className="label">{title}</span>
        {hint && <code className="empty__hint">{hint}</code>}
      </div>
    </div>
  );
}
