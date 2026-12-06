import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, Menu, Shield } from 'lucide-react';

export default function AdminTopbar({ adminUser, onOpenMobile }) {
  return (
    <header className="flex items-center justify-between border-b border-[#173F3A]/10 bg-white px-4 py-4 sm:px-6">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobile}
          aria-label="Open admin navigation"
          className="rounded-xl p-2 text-[#173F3A] hover:bg-[#F5F0E8] md:hidden"
        >
          <Menu className="h-5 w-5" />
        </button>
        <Link
          to="/dashboard"
          className="inline-flex items-center gap-1.5 rounded-xl bg-[#F5F0E8] px-3 py-1.5 text-xs font-semibold text-[#173F3A] hover:bg-[#D9E8C5]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Student View
        </Link>
      </div>

      <div className="flex items-center gap-3">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-[#D9E8C5] px-3 py-1 text-xs font-bold uppercase text-[#173F3A]">
          <Shield className="h-3.5 w-3.5" />
          {(adminUser?.role || 'admin').replace('_', ' ')}
        </span>
        <span className="hidden text-sm font-semibold text-[#242B28] sm:inline">
          {adminUser?.full_name}
        </span>
      </div>
    </header>
  );
}
