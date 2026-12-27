'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { cn } from '@/lib/utils';
import {
  LayoutDashboard,
  Brain,
  Target,
  GitBranch,
  Cpu,
  ListTodo,
  BarChart3,
  Activity,
  Webhook,
  Settings,
  Shield,
  Users,
  ChevronLeft,
  ChevronRight,
  Server,
  Zap,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { useAuthStore } from '@/lib/stores';

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard, exact: true },
  { name: 'Real-time', href: '/dashboard/realtime', icon: Zap },
  { name: 'ML Models', href: '/dashboard/models', icon: Brain },
  { name: 'Predictions', href: '/dashboard/predictions', icon: Target },
  { name: 'Pipelines', href: '/dashboard/pipelines', icon: GitBranch },
  { name: 'Decisions', href: '/dashboard/decisions', icon: Cpu },
  { name: 'Tasks', href: '/dashboard/tasks', icon: ListTodo },
  { name: 'Analytics', href: '/dashboard/analytics', icon: BarChart3 },
  { name: 'Health', href: '/dashboard/health', icon: Activity },
  { name: 'Webhooks', href: '/dashboard/webhooks', icon: Webhook },
];

const adminOnlyNavigation: Array<{ name: string; href: string; icon: typeof Shield; exact?: boolean }> = [
  { name: 'Admin', href: '/dashboard/admin', icon: Shield, exact: true },
  { name: 'Users', href: '/dashboard/admin/users', icon: Users },
  { name: 'System', href: '/dashboard/admin/system', icon: Server },
];

const settingsNav: { name: string; href: string; icon: typeof Settings; exact?: boolean } = {
  name: 'Settings',
  href: '/dashboard/settings',
  icon: Settings,
};

interface SidebarProps {
  mobileOpen?: boolean;
  onMobileClose?: () => void;
}

export function Sidebar({ mobileOpen = false, onMobileClose }: SidebarProps) {
  const pathname = usePathname();
  const { user } = useAuthStore();
  const [collapsed, setCollapsed] = useState(false);

  const isAdmin = Boolean(user?.roles?.includes('admin'));

  const isRouteActive = (href: string, exact?: boolean) => {
    if (exact) {
      return pathname === href;
    }
    return pathname === href || pathname.startsWith(`${href}/`);
  };

  const renderSidebarContent = (isMobileDrawer: boolean) => {
    const isCollapsed = !isMobileDrawer && collapsed;
    const secondaryItems = isAdmin
      ? [...adminOnlyNavigation, settingsNav]
      : [settingsNav];

    return (
      <div className="flex h-full flex-col">
        {/* Logo */}
        <div className="flex h-16 items-center justify-between border-b border-border px-4">
          {!isCollapsed && (
            <Link
              href="/dashboard"
              onClick={isMobileDrawer ? onMobileClose : undefined}
              className="flex items-center gap-2"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Cpu className="h-5 w-5" />
              </div>
              <span className="font-semibold text-foreground">IEAP</span>
            </Link>
          )}
          {isMobileDrawer ? (
            <Button
              variant="ghost"
              size="icon"
              onClick={onMobileClose}
              className="h-8 w-8"
              aria-label="Close navigation menu"
            >
              <X className="h-4 w-4" />
            </Button>
          ) : (
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setCollapsed(!collapsed)}
              className="h-8 w-8"
              aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            >
              {collapsed ? (
                <ChevronRight className="h-4 w-4" />
              ) : (
                <ChevronLeft className="h-4 w-4" />
              )}
            </Button>
          )}
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto p-3">
          <div className="space-y-1">
            {navigation.map((item) => {
              const isActive = isRouteActive(item.href, item.exact);
              return (
                <Link
                  key={item.name}
                  href={item.href}
                  onClick={isMobileDrawer ? onMobileClose : undefined}
                  className={cn(
                    'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                    isActive
                      ? 'bg-accent text-accent-foreground'
                      : 'text-muted-foreground hover:bg-accent/60 hover:text-foreground'
                  )}
                >
                  <item.icon className="h-5 w-5 shrink-0" />
                  {!isCollapsed && <span>{item.name}</span>}
                </Link>
              );
            })}
          </div>

          <div className="mt-6">
            {!isCollapsed && (
              <h3 className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                {isAdmin ? 'Administration' : 'Account'}
              </h3>
            )}
            <div className="space-y-1">
              {secondaryItems.map((item) => {
                const isActive = isRouteActive(item.href, item.exact);
                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    onClick={isMobileDrawer ? onMobileClose : undefined}
                    className={cn(
                      'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                      isActive
                        ? 'bg-accent text-accent-foreground'
                        : 'text-muted-foreground hover:bg-accent/60 hover:text-foreground'
                    )}
                  >
                    <item.icon className="h-5 w-5 shrink-0" />
                    {!isCollapsed && <span>{item.name}</span>}
                  </Link>
                );
              })}
            </div>
          </div>
        </nav>

        {/* Version */}
        {!isCollapsed && (
          <div className="border-t border-border p-4">
            <p className="text-xs text-muted-foreground">IEAP v2.0.0</p>
          </div>
        )}
      </div>
    );
  };

  return (
    <>
      {/* Desktop Sidebar */}
      <aside
        className={cn(
          'hidden md:flex flex-col border-r border-border bg-card transition-all duration-300 shrink-0',
          collapsed ? 'w-16' : 'w-64'
        )}
      >
        {renderSidebarContent(false)}
      </aside>

      {/* Mobile Drawer Overlay */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-black/50 backdrop-blur-xs"
            onClick={onMobileClose}
            aria-hidden="true"
          />
          <aside className="relative z-10 flex w-64 max-w-[80vw] flex-col border-r border-border bg-card shadow-xl">
            {renderSidebarContent(true)}
          </aside>
        </div>
      )}
    </>
  );
}
