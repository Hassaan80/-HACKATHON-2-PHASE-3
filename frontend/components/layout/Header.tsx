'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';
import { Button } from '@/components/ui/Button';
import { Container } from '@/components/layout/Container';
import { MessageSquare, CheckSquare } from 'lucide-react';
import { clsx } from 'clsx';

export function Header() {
  const { user, signOut, isLoading } = useAuth();
  const pathname = usePathname();

  const handleLogout = async () => {
    try {
      await signOut();
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const navLinks = [
    { href: '/dashboard', label: 'Tasks', icon: CheckSquare },
    { href: '/chat', label: 'Chat', icon: MessageSquare },
  ];

  return (
    <header className="border-b border-gray-200 bg-white">
      <Container className="flex items-center justify-between py-4">
        <div className="flex items-center gap-8">
          <h1 className="text-2xl font-bold text-gray-900">Todo App</h1>

          {user && (
            <nav className="flex items-center gap-1">
              {navLinks.map(({ href, label, icon: Icon }) => (
                <Link
                  key={href}
                  href={href}
                  className={clsx(
                    'flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                    pathname === href || pathname?.startsWith(href + '/')
                      ? 'bg-blue-100 text-blue-700'
                      : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                  )}
                >
                  <Icon className="w-4 h-4" />
                  {label}
                </Link>
              ))}
            </nav>
          )}
        </div>

        {user && (
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-sm font-medium text-gray-900">{user.email}</p>
              <p className="text-xs text-gray-500">Logged in</p>
            </div>

            <Button
              onClick={handleLogout}
              variant="secondary"
              size="sm"
              isLoading={isLoading}
              disabled={isLoading}
              aria-label="Sign out"
            >
              Sign Out
            </Button>
          </div>
        )}
      </Container>
    </header>
  );
}
