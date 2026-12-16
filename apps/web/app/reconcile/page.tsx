"use client";
import UploadPanel from "./upload-panel";
import WorkspaceNav from "../components/workspace-nav";
export default function ReconcilePage(){
 return <main className="shell">
  <header className="top"><div><div className="brand">Reconcile<span style={{color:"#1765c1"}}>IQ</span></div><div className="muted">Financial reconciliation workspace</div></div><span className="pill">ENGINEERING PREVIEW · SYNTHETIC DATA ONLY</span></header>
  <WorkspaceNav/>
  <section className="hero"><div className="pill" style={{display:"inline-block",background:"#ffffff18",color:"white",borderColor:"#ffffff30"}}>ACCURACY FIRST · AUDITABLE BY DESIGN</div><h1>Know what matches.<br/>Find what doesn’t.</h1><p>Compare bank activity with your ledger, surface unmatched entries and keep uncertain transactions under human review.</p></section>
  <UploadPanel/>
  <p className="footer">Use synthetic or anonymized files during preview testing. Do not upload live customer financial data until production security review and operational controls are complete.</p>
 </main>;
}
