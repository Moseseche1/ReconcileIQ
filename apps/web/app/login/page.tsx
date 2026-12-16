"use client";

import { FormEvent, useState } from "react";
import { createClient } from "../../lib/supabase/client";

export default function LoginPage() {
  const [mode, setMode] = useState<"signin" | "signup">("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError(""); setMessage("");
    try {
      const supabase = createClient();
      if (mode === "signup") {
        const { data, error: authError } = await supabase.auth.signUp({ email, password, options: { emailRedirectTo: `${window.location.origin}/auth/callback` } });
        if (authError) throw authError;
        if (!data.session) setMessage("Account created. Check your email to confirm your address, then sign in.");
        else window.location.assign("/");
      } else {
        const { error: authError } = await supabase.auth.signInWithPassword({ email, password });
        if (authError) throw authError;
        window.location.assign("/");
      }
    } catch (e) { setError(e instanceof Error ? e.message : "Authentication failed."); }
    finally { setBusy(false); }
  }

  return <main className="auth-shell"><section className="auth-card"><div className="brand">Reconcile<span style={{color:"#1765c1"}}>IQ</span></div><p className="muted">Secure financial reconciliation for teams.</p><h1>{mode === "signin" ? "Welcome back" : "Create your account"}</h1><form onSubmit={submit}><label>Email address</label><input type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)}/><label>Password</label><input type="password" autoComplete={mode === "signin" ? "current-password" : "new-password"} minLength={8} required value={password} onChange={e=>setPassword(e.target.value)}/><button disabled={busy}>{busy ? "Please wait…" : mode === "signin" ? "Sign in" : "Create account"}</button></form>{error && <p className="error">{error}</p>}{message && <p className="success">{message}</p>}<p className="switch">{mode === "signin" ? "New to ReconcileIQ?" : "Already have an account?"} <button className="text-button" onClick={()=>{setMode(mode === "signin" ? "signup" : "signin");setError("");setMessage("");}}>{mode === "signin" ? "Create account" : "Sign in"}</button></p><p className="fine">Use a work email. Your organization's financial records are protected by database-level access policies.</p></section></main>;
}
