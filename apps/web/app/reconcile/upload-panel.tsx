"use client";
import { useEffect, useState } from "react";
import { createClient } from "../../lib/supabase/client";

type Workspace = { organization_id: string; organizations: { name: string } | null };
type ParsedRow = { id: string; date: string; description: string; amount: string; currency: string; reference: string | null; source_row_number: number };
type ParsedFile = { rows: ParsedRow[]; total_rows: number; valid_rows: number; error_count: number; truncated: boolean };
type DbItem = { id: string; raw_data: { id: string } };
type Match = { bank_id: string; ledger_id: string; method: string; amount: string; currency: string };
const BUCKET = "reconcileiq-private";
const API = process.env.NEXT_PUBLIC_RECONCILEIQ_API_URL?.trim().replace(/\/+$/, "");

export default function UploadPanel() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [org, setOrg] = useState("");
  const [bank, setBank] = useState<File | null>(null);
  const [ledger, setLedger] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [matches, setMatches] = useState<Match[]>([]);
  const [counts, setCounts] = useState<{bank:number;ledger:number;matched:number;unmatched_bank:number;unmatched_ledger:number}|null>(null);

  useEffect(() => {
    void (async () => {
      const supabase = createClient();
      const { data, error } = await supabase.from("organization_memberships").select("organization_id,organizations(name)").order("created_at");
      if (error) { setError("Could not load organization workspaces: " + error.message); return; }
      const rows = (data ?? []) as unknown as Workspace[];
      setWorkspaces(rows);
      if (rows[0]) setOrg(rows[0].organization_id);
    })();
  }, []);

  async function parseFile(file: File, side: string, token: string): Promise<ParsedFile> {
    if (!API) throw new Error("The reconciliation API is not configured for this deployment. Please contact the administrator.");
    const form = new FormData();
    form.append("file", file);
    form.append("source_side", side);
    const response = await fetch(API + "/v1/import/preview", { method: "POST", headers: { Authorization: "Bearer " + token }, body: form });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "File validation failed.");
    if (data.truncated) throw new Error("This file exceeds the current 500-row processing batch. Split it into smaller files before importing.");
    return data as ParsedFile;
  }

  async function saveItems(organizationId: string, runId: string, side: string, rows: ParsedRow[]) {
    const supabase = createClient();
    const values = rows.map(row => ({
      organization_id: organizationId, run_id: runId, source_side: side,
      source_row_number: row.source_row_number, transaction_date: row.date,
      description: row.description, reference: row.reference, amount: row.amount,
      currency: row.currency, raw_data: row
    }));
    const { data, error: insertError } = await supabase.from("reconciliation_items").insert(values).select("id,raw_data");
    if (insertError) throw insertError;
    return new Map(((data ?? []) as DbItem[]).map(item => [item.raw_data.id, item.id]));
  }

  async function uploadAndReconcile(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(""); setMessage(""); setMatches([]); setCounts(null);
    if (!API) { setError("The reconciliation API is not configured for this deployment. Please contact the administrator."); return; }
    if (!org || !bank || !ledger) { setError("Choose a workspace and both source files."); return; }
    for (const file of [bank, ledger]) {
      const extension = file.name.split(".").pop()?.toLowerCase();
      if (!["csv", "xlsx"].includes(extension ?? "")) { setError("Only CSV and XLSX files are supported."); return; }
      if (file.size > 20 * 1024 * 1024) { setError("Each file must be 20 MB or smaller."); return; }
    }
    setBusy(true);
    let runId = "";
    const supabase = createClient();
    try {
      const { data: { session } } = await supabase.auth.getSession();
      if (!session) throw new Error("Your session has expired. Sign in again.");
      const { data: run, error: runError } = await supabase.from("reconciliation_runs")
        .insert({ organization_id: org, name: "Bank-to-ledger import " + new Date().toISOString().slice(0, 10), source_type: "bank_statement" })
        .select("id").single();
      if (runError) throw runError;
      runId = run.id;

      const parsed: Record<string, ParsedFile> = {};
      for (const [side, file] of [["bank", bank], ["ledger", ledger]] as const) {
        const safeName = file.name.replace(/[^a-zA-Z0-9._-]/g, "_").slice(-120);
        const path = org + "/" + runId + "/" + side + "/" + crypto.randomUUID() + "-" + safeName;
        const mime = file.type || (file.name.toLowerCase().endsWith(".csv") ? "text/csv" : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
        const { error: storageError } = await supabase.storage.from(BUCKET).upload(path, file, { contentType: mime, upsert: false });
        if (storageError) throw storageError;
        const parsedFile = await parseFile(file, side, session.access_token);
        if (parsedFile.valid_rows === 0) throw new Error("No valid transaction rows were found in " + file.name + ".");
        parsed[side] = parsedFile;
        const { error: metaError } = await supabase.from("reconciliation_imports").insert({
          organization_id: org, run_id: runId, source_side: side,
          original_filename: file.name, storage_path: path, mime_type: mime,
          size_bytes: file.size, status: "validated", row_count: parsedFile.valid_rows,
          error_count: parsedFile.error_count
        });
        if (metaError) throw metaError;
      }

      const response = await fetch(API + "/v1/reconcile/bank-ledger", {
        method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + session.access_token },
        body: JSON.stringify({ bank: parsed.bank.rows, ledger: parsed.ledger.rows })
      });
      const reconciliation = await response.json();
      if (!response.ok) throw new Error(reconciliation.detail || "Reconciliation engine failed.");
      const bankIds = await saveItems(org, runId, "bank", parsed.bank.rows);
      const ledgerIds = await saveItems(org, runId, "ledger", parsed.ledger.rows);
      for (const match of reconciliation.matches as Match[]) {
        const bankId = bankIds.get(match.bank_id);
        const ledgerId = ledgerIds.get(match.ledger_id);
        if (!bankId || !ledgerId) throw new Error("A matched row could not be mapped to its saved record.");
        const { error: bankUpdateError } = await supabase.from("reconciliation_items").update({ status: "matched", matched_item_id: ledgerId }).eq("id", bankId).eq("organization_id", org);
        if (bankUpdateError) throw bankUpdateError;
        const { error: ledgerUpdateError } = await supabase.from("reconciliation_items").update({ status: "matched", matched_item_id: bankId }).eq("id", ledgerId).eq("organization_id", org);
        if (ledgerUpdateError) throw ledgerUpdateError;
      }
      const { error: runUpdateError } = await supabase.from("reconciliation_runs").update({ status: "completed", completed_at: new Date().toISOString() }).eq("id", runId).eq("organization_id", org);
      if (runUpdateError) throw runUpdateError;
      const { error: importsUpdateError } = await supabase.from("reconciliation_imports").update({ status: "processed" }).eq("run_id", runId).eq("organization_id", org);
      if (importsUpdateError) throw importsUpdateError;
      setMatches(reconciliation.matches as Match[]);
      setCounts(reconciliation.counts);
      setMessage("Reconciliation completed and saved. " + parsed.bank.error_count + " bank row errors and " + parsed.ledger.error_count + " ledger row errors were excluded from matching.");
    } catch (e) {
      if (runId) await supabase.from("reconciliation_runs").update({ status: "failed" }).eq("id", runId).eq("organization_id", org);
      setError(e instanceof Error ? e.message : "Upload or reconciliation failed.");
    } finally { setBusy(false); }
  }

  return <section className="card upload-card">
    <h2>Import and reconcile bank and ledger files</h2>
    <p className="notice">Upload CSV or XLSX files up to 20 MB each. Files are stored privately; rows and match results are saved to your organization workspace. The current parser processes up to 500 valid rows per file.</p>
    <form onSubmit={uploadAndReconcile}>
      <label>Organization workspace</label>
      <select value={org} onChange={e => setOrg(e.target.value)} required>
        <option value="">Choose workspace</option>
        {workspaces.map(w => <option key={w.organization_id} value={w.organization_id}>{w.organizations?.name ?? "Workspace"}</option>)}
      </select>
      <div className="file-grid">
        <label>Bank statement<input type="file" accept=".csv,.xlsx" onChange={e => setBank(e.target.files?.[0] ?? null)} required /></label>
        <label>Ledger export<input type="file" accept=".csv,.xlsx" onChange={e => setLedger(e.target.files?.[0] ?? null)} required /></label>
      </div>
      <button disabled={busy || !workspaces.length}>{busy ? "Uploading and reconciling…" : "Upload and reconcile"}</button>
    </form>
    {error && <p className="error">{error}</p>}
    {message && <p className="success">{message}</p>}
    {counts && <div className="stats"><div className="stat"><strong>{counts.matched}</strong><span className="notice">Matched</span></div><div className="stat"><strong>{counts.unmatched_bank}</strong><span className="notice">Bank exceptions</span></div><div className="stat"><strong>{counts.unmatched_ledger}</strong><span className="notice">Ledger exceptions</span></div></div>}
    {matches.map(m => <p className="notice" key={m.bank_id}>{m.bank_id} ↔ {m.ledger_id} · {m.currency} {m.amount} · {m.method}</p>)}
  </section>;
}
