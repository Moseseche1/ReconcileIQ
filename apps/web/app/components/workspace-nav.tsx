"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
const links=[["/","Workspaces"],["/reconcile","Reconcile"],["/ledger","General ledger"],["/approvals","Approvals"],["/audit","Audit trail"],["/reports","Reports"]];
export default function WorkspaceNav(){const path=usePathname();return <nav className="workspace-nav">{links.map(([href,label])=><Link key={href} href={href} className={path===href?"active":""}>{label}</Link>)}</nav>;}
