import { NavLink } from 'react-router-dom';
import {
  Award,
  BookOpen,
  Bot,
  ChevronLeft,
  ChevronRight,
  Compass,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  RefreshCw,
  Settings,
  Sparkles,
  TrendingUp,
  Users,
  MessageSquare,
} from 'lucide-react';

export const DASHBOARD_NAV_ITEMS = [
  { label: 'Overview', to: '/dashboard', icon: LayoutDashboard, end: true },
  { label: 'My Learning', to: '/dashboard/my-learning', icon: BookOpen },
  { label: 'Explore Skills', to: '/dashboard/explore', icon: Compass },
  { label: 'Courses', to: '/dashboard/courses', icon: GraduationCap },
  { label: 'Skill Exchange', to: '/dashboard/skill-exchange', icon: RefreshCw },
  { label: 'AI Assistant', to: '/dashboard/ai-assistant', icon: Bot },
  { label: 'Mentorship', to: '/dashboard/mentorship', icon: Users },
  { label: 'Community', to: '/dashboard/community', icon: MessageSquare },
  { label: 'Progress', to: '/dashboard/progress', icon: TrendingUp },
  { label: 'Certificates', to: '/dashboard/certificates', icon: Award },
  { label: 'Settings', to: '/dashboard/settings', icon: Settings },
];

export default function Sidebar({
  user,
  profile,
  collapsed,
  mobileOpen,
  onToggleCollapse,
  onCloseMobile,
  onLogout,
}) {
  const initials = (user?.full_name || 'S')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <aside
      className={`dash-sidebar ${collapsed ? 'collapsed' : ''} ${
        mobileOpen ? 'mobile-open' : ''
      }`}
      aria-label="Dashboard sidebar navigation"
    >
      <div>
        <div className="dash-sidebar-header">
          <div className="dash-brand">
            <div className="dash-brand-icon">
              <Sparkles size={19} />
            </div>
            {!collapsed && (
              <div className="dash-brand-text">
                <span className="dash-brand-title">SkillSwap AI</span>
                <span className="dash-brand-tagline">
                  Learn Anything. Teach Something.
                </span>
              </div>
            )}
          </div>

          <button
            type="button"
            className="dash-collapse-btn"
            onClick={onToggleCollapse}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
          </button>
        </div>

        <nav className="dash-nav">
          {DASHBOARD_NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                onClick={onCloseMobile}
                title={collapsed ? item.label : undefined}
                className={({ isActive }) =>
                  `dash-nav-link ${isActive ? 'active' : ''}`
                }
              >
                <Icon size={18} style={{ flexShrink: 0 }} />
                {!collapsed && <span>{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>
      </div>

      <div className="dash-sidebar-footer">
        <div className="dash-user-mini">
          <div className="dash-avatar">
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
          {!collapsed && (
            <div style={{ minWidth: 0, flex: 1 }}>
              <div
                style={{
                  fontWeight: 700,
                  fontSize: '0.88rem',
                  color: 'var(--color-primary)',
                  whiteSpace: 'nowrap',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                }}
              >
                {user?.full_name}
              </div>
              <div
                style={{
                  fontSize: '0.76rem',
                  color: 'var(--color-text-muted)',
                  textTransform: 'capitalize',
                }}
              >
                {user?.role || 'learner'}
              </div>
            </div>
          )}
        </div>

        <button
          type="button"
          className="btn btn-outline"
          style={{
            width: '100%',
            padding: collapsed ? '0.55rem' : '0.55rem 0.9rem',
            fontSize: '0.85rem',
          }}
          onClick={onLogout}
          title="Sign out"
        >
          <LogOut size={16} />
          {!collapsed && <span>Sign out</span>}
        </button>
      </div>
    </aside>
  );
}
