import { Link, useLocation } from 'react-router-dom';
import { cn } from '@/lib/utils';
import { LayoutDashboard, ReceiptText, Settings, ListFilter, TrendingUp, Wallet } from 'lucide-react';

interface NavItemProps {
  to: string;
  label: string;
  icon: React.ReactNode;
  active: boolean;
}

function NavItem({ to, label, icon, active }: NavItemProps) {
  return (
    <Link
      to={to}
      className={cn(
        "flex items-center gap-2 px-3 py-2 rounded-md transition-colors",
        active 
          ? "bg-primary text-primary-foreground font-medium shadow-sm" 
          : "text-muted-foreground hover:bg-muted hover:text-foreground"
      )}
    >
      {icon}
      <span>{label}</span>
    </Link>
  );
}

export function Shell({ children }: { children: React.ReactNode }) {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Top Navbar */}
      <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 sticky top-0 z-50">
        <div className="container mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-6">
            <Link to="/" className="flex items-center gap-2 font-bold text-xl tracking-tight">
              <div className="w-8 h-8 rounded-lg bg-emerald-600 flex items-center justify-center text-white shadow-lg">
                B
              </div>
              <span>Budget</span>
            </Link>

            <nav className="hidden md:flex items-center gap-1">
              <NavItem 
                to="/accounts" 
                label="Accounts" 
                icon={<LayoutDashboard className="h-4 w-4" />} 
                active={location.pathname === '/accounts'} 
              />
              <NavItem 
                to="/transactions" 
                label="Transactions" 
                icon={<ReceiptText className="h-4 w-4" />} 
                active={location.pathname === '/transactions'} 
              />
              <NavItem 
                to="/rules" 
                label="Rules" 
                icon={<ListFilter className="h-4 w-4" />} 
                active={location.pathname === '/rules'} 
              />
              <NavItem 
                to="/budget" 
                label="Budget" 
                icon={<TrendingUp className="h-4 w-4" />} 
                active={location.pathname === '/budget'} 
              />
              <NavItem 
                to="/reports" 
                label="Reports" 
                icon={<Wallet className="h-4 w-4" />} 
                active={location.pathname === '/reports'} 
              />
            </nav>
          </div>

          <div className="flex items-center gap-4">
            <Link to="/settings" className="text-muted-foreground hover:text-foreground">
              <Settings className="h-5 w-5" />
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1">
        {children}
      </main>

      {/* Footer */}
      <footer className="border-t py-6 bg-muted/30">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          &copy; {new Date().getFullYear()} Budget Platform. All rights reserved.
        </div>
      </footer>
    </div>
  );
}
