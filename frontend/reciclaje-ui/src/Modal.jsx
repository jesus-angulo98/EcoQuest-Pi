export default function Modal({ open, onClose, title, children, actions }) {
  if (!open) return null;
  return (
    <div className="modal-backdrop" onClick={(e)=>{ if(e.target===e.currentTarget) onClose?.(); }}>
      <div className="modal" role="dialog" aria-modal="true">
        <h3>{title}</h3>
        <div>{children}</div>
        <div className="row" style={{marginTop:12}}>{actions}</div>
      </div>
    </div>
  );
}
