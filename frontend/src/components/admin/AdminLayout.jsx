import React, { useEffect, useState } from 'react';
import { Link, Outlet } from 'react-router-dom';
import { ShieldAlert } from 'lucide-react';
import { fetchAdminSession } from '../../services/adminService';
import AdminSidebar from './AdminSidebar';
import AdminTopbar from './AdminTopbar';

export default function AdminLayout() {
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);
  const [forbidden, setForbidden] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const verify = async () => {
      try {
        const data = await fetchAdminSession();
        setSession(data);
      } catch {
        setForbidden(true);
      } finally {
        setLoading(false);
      }
    };
    verify();
  }, []);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F5F0E8] text-sm font-medium text-[#173F3A]">
        Verifying administrative permissions...
      </div>
    );
  }

  if (forbidden || !session) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F5F0E8] p-4">
        <div className="max-w-md rounded-2xl bg-white p-8 text-center shadow-sm">
          <ShieldAlert className="mx-auto h-12 w-12 text-red-600" />
          <h1 className="mt-4 text-xl font-bold text-[#173F3A]">
            Administrative Access Required
          </h1>
          <p className="mt-2 text-sm text-[#242B28]/75">
            Your account does not have permission to access the SkillSwap AI Admin Portal.
          </p>
          <Link
            to="/dashboard"
            className="mt-6 inline-block rounded-xl bg-[#173F3A] px-5 py-2.5 text-sm font-semibold text-white"
          >
            Return to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen bg-[#F5F0E8]">
      <AdminSidebar
        permissions={session.permissions}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />
      <div className="flex flex-1 flex-col min-w-0">
        <AdminTopbar
          adminUser={session.user}
          onOpenMobile={() => setMobileOpen(true)}
        />
        <main className="flex-1 p-4 sm:p-6">
          <Outlet
            context={{
              adminUser: session.user,
              permissions: session.permissions,
            }}
          />
        </main>
      </div>
    </div>
  );
}
