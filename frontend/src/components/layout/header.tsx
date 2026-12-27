'use client';

import { Bell, Search, User, LogOut, Settings, Moon, Sun, Menu } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { useAuthStore } from '@/lib/stores';
import { useRouter } from 'next/navigation';
import { useState, useEffect, FormEvent } from 'react';

const QUICK_ROUTES = [
  { label: 'Dashboard', href: '/dashboard', keywords: ['home', 'overview', 'dashboard'] },
  { label: 'Real-time', href: '/dashboard/realtime', keywords: ['live', 'stream', 'websocket', 'realtime'] },
  { label: 'ML Models', href: '/dashboard/models', keywords: ['ml', 'models', 'train', 'deploy'] },
  { label: 'Predictions', href: '/dashboard/predictions', keywords: ['predict', 'inference', 'anomaly', 'forecast', 'churn'] },
  { label: 'Pipelines', href: '/dashboard/pipelines', keywords: ['etl', 'data', 'pipeline'] },
  { label: 'Decisions', href: '/dashboard/decisions', keywords: ['approve', 'autonomous', 'decision'] },
  { label: 'Tasks', href: '/dashboard/tasks', keywords: ['agents', 'jobs', 'task'] },
  { label: 'Analytics', href: '/dashboard/analytics', keywords: ['charts', 'metrics', 'analytics'] },
  { label: 'System Health', href: '/dashboard/health', keywords: ['status', 'uptime', 'health'] },
  { label: 'Webhooks', href: '/dashboard/webhooks', keywords: ['events', 'webhook'] },
  { label: 'Settings', href: '/dashboard/settings', keywords: ['profile', 'account', 'settings'] },
];

interface HeaderProps {
  onMenuClick?: () => void;
}

export function Header({ onMenuClick }: HeaderProps) {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const [theme, setTheme] = useState<'light' | 'dark'>('light');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchFocused, setSearchFocused] = useState(false);

  useEffect(() => {
    const savedTheme = localStorage.getItem('theme') as 'light' | 'dark' | null;
    if (savedTheme) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setTheme(savedTheme);
      document.documentElement.classList.toggle('dark', savedTheme === 'dark');
    }
  }, []);

  const toggleTheme = () => {
    const newTheme = theme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
    localStorage.setItem('theme', newTheme);
    document.documentElement.classList.toggle('dark', newTheme === 'dark');
  };

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  const matchingRoutes = searchQuery.trim()
    ? QUICK_ROUTES.filter((r) => {
        const q = searchQuery.toLowerCase();
        return (
          r.label.toLowerCase().includes(q) ||
          r.keywords.some((k) => k.includes(q))
        );
      })
    : [];

  const handleSearchSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (matchingRoutes.length > 0) {
      router.push(matchingRoutes[0].href);
      setSearchQuery('');
      setSearchFocused(false);
    }
  };

  const getInitials = (name?: string) => {
    if (!name) {return 'U';}
    return name
      .split(' ')
      .map((n) => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <header className="flex h-16 items-center justify-between border-b border-border bg-card px-4 md:px-6 shrink-0">
      {/* Left: Mobile Menu + Search */}
      <div className="flex items-center gap-3 flex-1 max-w-md">
        <Button
          variant="ghost"
          size="icon"
          onClick={onMenuClick}
          className="md:hidden shrink-0"
          aria-label="Open navigation menu"
        >
          <Menu className="h-5 w-5" />
        </Button>

        <form onSubmit={handleSearchSubmit} className="relative flex-1 max-w-xs">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            type="search"
            placeholder="Jump to page..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onFocus={() => setSearchFocused(true)}
            onBlur={() => setTimeout(() => setSearchFocused(false), 150)}
            className="w-full pl-9"
          />
          {searchFocused && matchingRoutes.length > 0 && (
            <div className="absolute left-0 right-0 top-full z-50 mt-1 rounded-md border border-border bg-popover p-1 shadow-md">
              {matchingRoutes.map((route) => (
                <button
                  key={route.href}
                  type="button"
                  onMouseDown={() => {
                    router.push(route.href);
                    setSearchQuery('');
                    setSearchFocused(false);
                  }}
                  className="flex w-full items-center justify-between rounded-sm px-3 py-2 text-left text-sm text-popover-foreground hover:bg-accent"
                >
                  <span>{route.label}</span>
                  <span className="text-xs text-muted-foreground">{route.href}</span>
                </button>
              ))}
            </div>
          )}
        </form>
      </div>

      {/* Right: Actions */}
      <div className="flex items-center gap-2 md:gap-3">
        {/* Theme Toggle */}
        <Button
          variant="ghost"
          size="icon"
          onClick={toggleTheme}
          aria-label="Toggle theme"
        >
          {theme === 'light' ? (
            <Moon className="h-5 w-5" />
          ) : (
            <Sun className="h-5 w-5" />
          )}
        </Button>

        {/* Notifications */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="Notifications">
              <Bell className="h-5 w-5" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-80">
            <DropdownMenuLabel>Notifications</DropdownMenuLabel>
            <DropdownMenuSeparator />
            <div className="p-4 text-center text-sm text-muted-foreground">
              You&apos;re all caught up — no unread notifications.
            </div>
          </DropdownMenuContent>
        </DropdownMenu>

        {/* User Menu */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" className="relative h-9 w-9 rounded-full p-0">
              <Avatar className="h-9 w-9">
                <AvatarFallback className="bg-primary text-primary-foreground text-xs font-semibold">
                  {getInitials(user?.username)}
                </AvatarFallback>
              </Avatar>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56">
            <DropdownMenuLabel>
              <div className="flex flex-col space-y-1">
                <p className="text-sm font-medium">{user?.username || 'User'}</p>
                <p className="text-xs text-muted-foreground">{user?.email}</p>
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => router.push('/dashboard/settings')}>
              <User className="mr-2 h-4 w-4" />
              Profile
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => router.push('/dashboard/settings')}>
              <Settings className="mr-2 h-4 w-4" />
              Settings
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={handleLogout} className="text-destructive focus:text-destructive">
              <LogOut className="mr-2 h-4 w-4" />
              Log out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
