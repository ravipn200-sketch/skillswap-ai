import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ChevronLeft, ChevronRight, Plus, Search, Sparkles } from 'lucide-react';
import {
  enrollInCourse,
  fetchCourses,
  saveCourse,
  unsaveCourse,
} from '../services/courseService';
import { fetchSkillCategories } from '../services/skillService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import CourseCard from '../components/courses/CourseCard';

export default function CourseMarketplacePage() {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [difficulty, setDifficulty] = useState('');
  const [sort, setSort] = useState('newest');
  const [page, setPage] = useState(1);

  const [categories, setCategories] = useState([]);
  const [catalog, setCatalog] = useState({ items: [], total: 0, page: 1, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [savingId, setSavingId] = useState('');
  const [enrollingId, setEnrollingId] = useState('');
  const [toast, setToast] = useState('');

  useEffect(() => {
    fetchSkillCategories()
      .then((cats) => setCategories(cats || []))
      .catch(() => {});
  }, []);

  const loadCourses = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const params = { page, limit: 9, sort };
      if (query.trim()) params.q = query.trim();
      if (category) params.category = category;
      if (difficulty) params.difficulty = difficulty;
      const data = await fetchCourses(params);
      setCatalog(data || { items: [], total: 0, page: 1, total_pages: 1 });
    } catch (err) {
      setError(err.message || 'Unable to load courses.');
    } finally {
      setLoading(false);
    }
  }, [query, category, difficulty, sort, page]);

  useEffect(() => {
    const timer = setTimeout(loadCourses, 180);
    return () => clearTimeout(timer);
  }, [loadCourses]);

  const handleToggleSave = async (course) => {
    setSavingId(course.course_id);
    try {
      if (course.is_saved) {
        await unsaveCourse(course.course_id);
        setToast(`Removed "${course.title}" from saved courses.`);
      } else {
        await saveCourse(course.course_id);
        setToast(`Saved "${course.title}".`);
      }
      setCatalog((prev) => ({
        ...prev,
        items: prev.items.map((item) =>
          item.course_id === course.course_id ? { ...item, is_saved: !item.is_saved } : item
        ),
      }));
    } catch (err) {
      setToast(err.message || 'Could not update saved state.');
    } finally {
      setSavingId('');
    }
  };

  const handleEnroll = async (course) => {
    setEnrollingId(course.course_id);
    try {
      await enrollInCourse(course.course_id);
      setToast(`Enrolled in "${course.title}"!`);
      setCatalog((prev) => ({
        ...prev,
        items: prev.items.map((item) =>
          item.course_id === course.course_id
            ? { ...item, is_enrolled: true, enrollment_count: item.enrollment_count + 1 }
            : item
        ),
      }));
    } catch (err) {
      setToast(err.message || 'Unable to enroll.');
    } finally {
      setEnrollingId('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="card"
        style={{
          backgroundColor: 'var(--color-primary)',
          color: '#FFFFFF',
          padding: '2.25rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.15rem',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <span className="badge badge-accent">
            <Sparkles size={13} />
            Course Marketplace
          </span>
          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
            <Link
              to="/dashboard/instructor"
              className="btn"
              style={{
                backgroundColor: 'rgba(255, 255, 255, 0.14)',
                color: '#FFFFFF',
                border: '1px solid rgba(255, 255, 255, 0.25)',
                padding: '0.45rem 0.9rem',
                fontSize: '0.84rem',
              }}
            >
              Instructor Studio
            </Link>
            <Link
              to="/dashboard/instructor/courses/create"
              className="btn btn-secondary"
              style={{ padding: '0.45rem 0.95rem', fontSize: '0.84rem' }}
            >
              <Plus size={15} />
              Create Course
            </Link>
          </div>
        </div>

        <h1 style={{ color: '#FFFFFF', fontSize: 'clamp(1.7rem, 3vw, 2.35rem)' }}>
          Find the Knowledge That Moves You Forward
        </h1>
        <p style={{ color: 'rgba(255, 255, 255, 0.86)', maxWidth: '640px' }}>
          Explore courses, learn from experienced instructors, and turn your curiosity into practical
          skills.
        </p>

        <div style={{ position: 'relative', maxWidth: '620px' }}>
          <Search
            size={18}
            style={{
              position: 'absolute',
              left: '1rem',
              top: '50%',
              transform: 'translateY(-50%)',
              color: 'var(--color-text-muted)',
            }}
          />
          <input
            type="search"
            className="form-input"
            style={{
              paddingLeft: '2.75rem',
              borderRadius: 'var(--radius-pill)',
              backgroundColor: '#FFFFFF',
              color: 'var(--color-text, #242B28)',
              caretColor: 'var(--color-text, #242B28)',
            }}
            placeholder="Search courses by title, skill, or instructor..."
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setPage(1);
            }}
          />
        </div>
      </motion.section>

      {toast && (
        <div
          role="status"
          style={{
            padding: '0.75rem 1rem',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--color-success-bg)',
            color: 'var(--color-success)',
            fontSize: '0.9rem',
            fontWeight: 600,
            display: 'flex',
            justifyContent: 'space-between',
          }}
        >
          <span>{toast}</span>
          <button
            type="button"
            onClick={() => setToast('')}
            style={{ background: 'none', border: 'none', cursor: 'pointer', fontWeight: 700 }}
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Filters */}
      <div
        className="card"
        style={{
          padding: '1rem 1.25rem',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))',
          gap: '0.85rem',
          alignItems: 'end',
        }}
      >
        <div className="form-field">
          <label htmlFor="mc-cat" className="form-label">Category</label>
          <select
            id="mc-cat"
            className="form-input"
            value={category}
            onChange={(e) => {
              setCategory(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c.slug} value={c.name}>{c.name}</option>
            ))}
          </select>
        </div>

        <div className="form-field">
          <label htmlFor="mc-diff" className="form-label">Difficulty</label>
          <select
            id="mc-diff"
            className="form-input"
            value={difficulty}
            onChange={(e) => {
              setDifficulty(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All Levels</option>
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Advanced">Advanced</option>
            <option value="All Levels">All Levels</option>
          </select>
        </div>

        <div className="form-field">
          <label htmlFor="mc-sort" className="form-label">Sort by</label>
          <select
            id="mc-sort"
            className="form-input"
            value={sort}
            onChange={(e) => {
              setSort(e.target.value);
              setPage(1);
            }}
          >
            <option value="newest">Recently Published</option>
            <option value="popular">Most Popular</option>
            <option value="rating">Highest Rated</option>
          </select>
        </div>

        <button
          type="button"
          className="btn btn-outline"
          onClick={() => {
            setQuery('');
            setCategory('');
            setDifficulty('');
            setSort('newest');
            setPage(1);
          }}
        >
          Reset
        </button>
      </div>

      {/* Results */}
      {loading ? (
        <LoadingState message="Loading published courses..." />
      ) : error ? (
        <ErrorState title="Could not load courses" message={error} onRetry={loadCourses} />
      ) : catalog.items.length === 0 ? (
        <EmptyState
          title="No published courses found"
          description="Be the first instructor to publish a course in this category, or adjust your filters."
          action={
            <Link to="/dashboard/instructor/courses/create" className="btn btn-primary">
              <Plus size={16} />
              Create a Course
            </Link>
          }
        />
      ) : (
        <>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: '1.25rem',
            }}
          >
            {catalog.items.map((course) => (
              <CourseCard
                key={course.course_id}
                course={course}
                onToggleSave={handleToggleSave}
                onEnroll={handleEnroll}
                savingId={savingId}
                enrollingId={enrollingId}
              />
            ))}
          </div>

          {catalog.total_pages > 1 && (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '0.75rem' }}>
              <button
                type="button"
                className="btn btn-outline"
                disabled={catalog.page <= 1}
                onClick={() => setPage((p) => p - 1)}
              >
                <ChevronLeft size={16} />
                Previous
              </button>
              <span style={{ fontWeight: 600 }}>
                Page {catalog.page} of {catalog.total_pages}
              </span>
              <button
                type="button"
                className="btn btn-outline"
                disabled={catalog.page >= catalog.total_pages}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
                <ChevronRight size={16} />
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
