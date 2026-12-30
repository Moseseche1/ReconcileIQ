"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  ["/", "Overview", "Home"],
  ["/reconcile", "Reconcile", "Reconcile"],
  ["/ledger", "Ledger", "Ledger"],
  ["/approvals", "Approvals", "Approvals"],
  ["/audit", "Audit", "Audit trail"],
  ["/reports", "Reports", "Reports"],
] as const;

export default function WorkspaceNav() {
  const path = usePathname();
  return (
    <>
      <nav className="workspace-nav" aria-label="Workspace navigation">
        {links.map(([href, mobileLabel, desktopLabel]) => (
          <Link key={href} href={href} className={path === href ? "active" : ""} aria-current={path === href ? "page" : undefined}>
            <span className="nav-desktop-label">{desktopLabel}</span>
            <span className="nav-mobile-label">{mobileLabel}</span>
          </Link>
        ))}
      </nav>
      <nav className="mobile-bottom-nav" aria-label="Mobile primary navigation">
        {links.map(([href, mobileLabel]) => (
          <Link key={href} href={href} className={path === href ? "active" : ""} aria-current={path === href ? "page" : undefined}>
            <span className="mobile-nav-mark" aria-hidden="true">{mobileLabel === "Overview" ? "⌂" : mobileLabel === "Reconcile" ? "⇄" : mobileLabel === "Ledger" ? "▤" : mobileLabel === "Approvals" ? "✓" : mobileLabel === "Audit" ? "◷" : "▥"}</span>
            <span>{mobileLabel}</span>
          </Link>
        ))}
      </nav>
    </>
  );
}
