/** A link button that stays visibly unavailable until its detail is filled in. */
export function ActionLink({ href, label, missing, primary }: { href: string | null; label: string; missing: string; primary?: boolean }) {
  const className = primary ? "btn btn-primary" : "btn";
  if (!href) {
    return (
      <button type="button" className={className} disabled>
        {label} · add {missing}
      </button>
    );
  }
  return (
    <a className={className} href={href} target="_blank" rel="noopener noreferrer">
      {label}
    </a>
  );
}
