import {
  GitPullRequest,
  Home,
  ListChecks,
  Network,
  UsersRound
} from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/router";
import { ReactNode } from "react";

const navItems = [
  { href: "/", label: "Home", icon: Home },
  { href: "/dashboard", label: "PRs", icon: GitPullRequest },
  { href: "/team", label: "Team", icon: UsersRound },
  { href: "/branches", label: "Branches", icon: Network },
  { href: "/readiness", label: "Readiness", icon: ListChecks }
];

type LayoutProps = {
  children: ReactNode;
  title?: string;
};

export function Layout({ children, title = "Student Team PR Dashboard" }: LayoutProps) {
  const router = useRouter();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link href="/" className="brand" aria-label="Student Team PR Dashboard">
          <GitPullRequest size={24} />
          <span>PR Dashboard</span>
        </Link>
        <nav className="nav-list" aria-label="Primary">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = router.pathname === item.href || router.pathname.startsWith(`${item.href}/`);
            return (
              <Link key={item.href} href={item.href} className={active ? "nav-item active" : "nav-item"}>
                <Icon size={18} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>
      <main className="main-content">
        <header className="page-header">
          <h1>{title}</h1>
        </header>
        {children}
      </main>
    </div>
  );
}
