import React from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, CheckCircle2, Clock } from 'lucide-react';

export default function CourseProgressList({ courses = [] }) {
  return (
    <div className="rounded-2xl bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold text-[#173F3A]">Course Progress</h2>
        <Link
          to="/dashboard/courses"
          className="text-xs font-semibold text-[#173F3A] underline"
        >
          Browse Courses
        </Link>
      </div>

      {courses.length === 0 ? (
        <div className="mt-6 rounded-xl border border-dashed border-[#242B28]/15 bg-[#F5F0E8]/40 p-8 text-center">
          <BookOpen className="mx-auto h-8 w-8 text-[#173F3A]/40" />
          <p className="mt-2 text-sm font-medium text-[#173F3A]">
            No enrolled courses yet
          </p>
          <p className="mt-1 text-xs text-[#242B28]/65">
            Enroll in a course from the marketplace to track lesson completion.
          </p>
        </div>
      ) : (
        <div className="mt-4 space-y-4">
          {courses.map((course) => {
            const isCompleted = course.status === 'completed';
            return (
              <div
                key={course.enrollment_id || course.course_id}
                className="rounded-xl border border-[#F5F0E8] bg-[#F5F0E8]/35 p-4"
              >
                <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <Link
                      to={`/dashboard/learn/${course.course_id}`}
                      className="text-sm font-bold text-[#173F3A] hover:underline"
                    >
                      {course.title}
                    </Link>
                    <p className="text-xs text-[#242B28]/70">
                      Instructor: {course.instructor}
                    </p>
                  </div>

                  <span
                    className={`inline-flex items-center gap-1 self-start rounded-full px-3 py-1 text-xs font-semibold ${
                      isCompleted
                        ? 'bg-[#D9E8C5] text-[#173F3A]'
                        : 'bg-white text-[#242B28]'
                    }`}
                  >
                    {isCompleted ? (
                      <CheckCircle2 className="h-3.5 w-3.5" />
                    ) : (
                      <Clock className="h-3.5 w-3.5" />
                    )}
                    {isCompleted ? 'Completed' : 'In Progress'}
                  </span>
                </div>

                <div className="mt-3">
                  <div className="flex items-center justify-between text-xs font-medium text-[#242B28]/80">
                    <span>
                      {course.completed_lessons} / {course.total_lessons} lessons completed
                    </span>
                    <span>{course.completion_percentage}%</span>
                  </div>
                  <div className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-white">
                    <div
                      className="h-full rounded-full bg-[#173F3A] transition-all"
                      style={{ width: `${course.completion_percentage}%` }}
                    />
                  </div>
                </div>

                <div className="mt-3 flex flex-wrap gap-4 text-[11px] text-[#242B28]/60">
                  {course.enrolled_at && (
                    <span>
                      Enrolled: {new Date(course.enrolled_at).toLocaleDateString()}
                    </span>
                  )}
                  {course.last_accessed_at && (
                    <span>
                      Last accessed:{' '}
                      {new Date(course.last_accessed_at).toLocaleDateString()}
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
