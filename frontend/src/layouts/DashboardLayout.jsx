import { useState } from 'react';
import { Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import Sidebar from '../components/dashboard/Sidebar';
import Topbar from '../components/dashboard/Topbar';
import './DashboardLayout.css';

export default function DashboardLayout() {
  const { user, profile, logout } = useAuth();
  const navigate = useNavigate();

  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  const handleLogout = async () => {
    await logout();
    navigate('/', { replace: true });
  };

  return (
    <div className="dash-shell">
      {mobileOpen && (
        <div
          className="dash-mobile-backdrop"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      )}

      <Sidebar
        user={user}
        profile={profile}
        collapsed={collapsed}
        mobileOpen={mobileOpen}
        onToggleCollapse={() => setCollapsed((prev) => !prev)}
        onCloseMobile={() => setMobileOpen(false)}
        onLogout={handleLogout}
      />

      <div className="dash-main-wrap">
        <Topbar
          user={user}
          profile={profile}
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          unreadCount={unreadCount}
          onToggleMobileMenu={() => setMobileOpen(true)}
          onToggleNotifications={() => setNotificationsOpen((prev) => !prev)}
          onLogout={handleLogout}
        />

        <main className="dash-content">
          <Outlet
            context={{
              searchQuery,
              notificationsOpen,
              setNotificationsOpen,
              setUnreadCount,
            }}
          />
        </main>
      </div>
    </div>
  );
}
