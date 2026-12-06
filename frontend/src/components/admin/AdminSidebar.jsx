import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  Award,
  BarChart2,
  Bot,
  Compass,
  FileText,
  Flag,
  GraduationCap,
  LayoutDashboard,
  MessageSquare,
  RefreshCw,
  ShieldCheck,
  Users,
  X,
} from 'lucide-react';

const ADMIN_NAV_ITEMS = [
  { label: 'Overview', to: '/admin', icon: LayoutDashboard, perm: 'admin.overview', end: true },
  { label: 'Users', to: '/admin/users', icon: Users, perm: 'users.read' },
  { label: 'Skills', to: '/admin/skills', icon: Compass, perm: 'skills.review' },
  { label: 'Courses', to: '/admin/courses', icon: GraduationCap, perm: 'courses.review' },
  { label: 'Communities', to: '/admin/communities', icon: MessageSquare, perm: 'communities.moderate' },
  { label: 'Reports', to: '/admin/moderation', icon: Flag, perm: 'reports.review' },
  { label: 'Mentorship', to: '/admin/mentorship', icon: Users, perm: 'mentorship.read' },
  { label: 'Skill Exchanges', to: '/admin/exchanges', icon: RefreshCw, perm: 'exchanges.read' },
  { label: 'Certificates', to: '/admin/certificates', icon: Award, perm: 'certificates.revoke' },
  { label: 'AI Usage', to: '/admin/ai-usage', icon: Bot, perm: 'ai_usage.read' },
  { label: 'Analytics', to: '/admin/analytics', icon: BarChart2, perm: 'analytics.read' },
  { label: 'Audit Logs', to: '/admin/audit-logs', icon: FileText, perm: 'audit.read' },
];

export default function AdminSidebar({ permissions = [], mobileOpen = false, onCloseMobile }) {
  const permSet = new Set(permissions);
  const visibleItems = ADMIN_NAV_ITEMS.filter((item) => permSet.has(item.perm));

  const navContent = (
    <>
      <div className="flex items-center justify-between border-b border-white/10 px-6 py-5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#D9E8C5] text-[#173F3A]">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <p className="text-sm font-bold">SkillSwap Admin</p>
            <p className="text-[11px] text-[#D9E8C5]/80">Platform Governance</p>
          </div>
        </div>
        {onCloseMobile && (
          <button
            type="button"
            onClick={onCloseMobile}
            aria-label="Close navigation menu"
            className="rounded-lg p-1.5 text-white/80 hover:bg-white/10 md:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        )}
      </div>

      <nav aria-label="Admin sidebar navigation" className="flex-1 space-y-1 p-3 overflow-y-auto">
        {visibleItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              onClick={onCloseMobile}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? 'bg-[#D9E8C5] text-[#173F3A] font-semibold'
                    : 'text-white/80 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </>
  );

  return (
    <>
      <aside className="w-64 shrink-0 border-r border-[#173F3A]/10 bg-[#173F3A] text-white hidden md:flex md:flex-col">
        {navContent}
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-black/45"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <aside className="relative z-10 flex w-64 flex-col bg-[#173F3A] text-white shadow-xl">
            {navContent}
          </aside>
        </div>
      )}
    </>
  );
}
