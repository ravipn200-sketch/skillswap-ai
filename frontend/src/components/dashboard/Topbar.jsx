import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Bell, HelpCircle, LogOut, Menu, Search, Settings, User } from 'lucide-react';

export default function Topbar({
  user,
  profile,
  searchQuery,
  onSearchChange,
  unreadCount = 0,
  onToggleMobileMenu,
  onToggleNotifications,
  onLogout,
}) {
  const [profileOpen, setProfileOpen] = useState(false);
  const [helpOpen, setHelpOpen] = useState(false);

  const initials = (user?.full_name || 'S')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <header className="dash-topbar">
      <div className="dash-topbar-left">
        <button
          type="button"
          className="dash-mobile-menu-btn"
          onClick={onToggleMobileMenu}
          aria-label="Open navigation menu"
        >
          <Menu size={20} />
        </button>

        <div className="dash-search-wrap">
          <Search
            size={16}
            style={{
              position: 'absolute',
              left: '0.85rem',
              top: '50%',
              transform: 'translateY(-50%)',
              color: 'var(--color-text-muted)',
            }}
          />
          <input
            type="search"
            className="dash-search-input"
            placeholder="Search skills, courses, or topics..."
            aria-label="Search skills, courses, or topics"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
          />
        </div>
      </div>

      <div className="dash-topbar-actions">
        <button
          type="button"
          className="dash-icon-btn"
          onClick={onToggleNotifications}
          aria-label="Toggle notifications"
        >
          <Bell size={18} />
          {unreadCount > 0 && <span className="dash-unread-dot" />}
        </button>

        <button
          type="button"
          className="dash-icon-btn"
          onClick={() => {
            setHelpOpen((prev) => !prev);
            setProfileOpen(false);
          }}
          aria-label="Help and support"
        >
          <HelpCircle size={18} />
        </button>

        <button
          type="button"
          onClick={() => {
            setProfileOpen((prev) => !prev);
            setHelpOpen(false);
          }}
          aria-label="Open profile menu"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            background: 'var(--color-surface)',
            border: '1px solid var(--color-border)',
            borderRadius: 'var(--radius-pill)',
            padding: '0.25rem 0.7rem 0.25rem 0.25rem',
            cursor: 'pointer',
          }}
        >
          <div className="dash-avatar" style={{ width: '32px', height: '32px', fontSize: '0.8rem' }}>
            {profile?.profile_image || user?.profile_image ? (
              <img
                src={profile?.profile_image || user?.profile_image}
                alt={user?.full_name}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            ) : (
              initials
            )}
          </div>
          <span style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--color-primary)' }}>
            {user?.full_name?.split(' ')[0]}
          </span>
        </button>

        {helpOpen && (
          <div className="dash-dropdown" style={{ width: '260px', padding: '0.9rem' }}>
            <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)' }}>
              Need help getting started?
            </strong>
            <p style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)', marginTop: '0.35rem' }}>
              Update your skills or availability anytime from your onboarding profile.
            </p>
            <Link
              to="/onboarding?step=3"
              className="btn btn-outline"
              style={{ width: '100%', marginTop: '0.65rem', padding: '0.45rem 0.75rem', fontSize: '0.82rem' }}
              onClick={() => setHelpOpen(false)}
            >
              Edit Skills &amp; Profile
            </Link>
          </div>
        )}

        {profileOpen && (
          <div className="dash-dropdown">
            <div style={{ padding: '0.55rem 0.75rem', borderBottom: '1px solid var(--color-border)' }}>
              <div style={{ fontWeight: 700, fontSize: '0.88rem', color: 'var(--color-primary)' }}>
                {user?.full_name}
              </div>
              <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                {user?.email}
              </div>
            </div>

            <Link
              to="/onboarding"
              onClick={() => setProfileOpen(false)}
              className="dash-nav-link"
              style={{ marginTop: '0.25rem' }}
            >
              <User size={16} />
              <span>Edit Onboarding Profile</span>
            </Link>
            <Link
              to="/dashboard/settings"
              onClick={() => setProfileOpen(false)}
              className="dash-nav-link"
            >
              <Settings size={16} />
              <span>Settings</span>
            </Link>
            <button
              type="button"
              onClick={() => {
                setProfileOpen(false);
                onLogout();
              }}
              className="dash-nav-link"
              style={{
                width: '100%',
                border: 'none',
                background: 'none',
                cursor: 'pointer',
                color: 'var(--color-danger)',
              }}
            >
              <LogOut size={16} />
              <span>Sign out</span>
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
