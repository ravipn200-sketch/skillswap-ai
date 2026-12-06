import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Bookmark, ChevronLeft, ChevronRight, Plus, Sparkles } from 'lucide-react';
import {
  fetchSkillCategories,
  fetchSkills,
  saveSkill,
  searchSkills,
  unsaveSkill,
} from '../services/skillService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import SkillSearchBar from '../components/skills/SkillSearchBar';
import SkillCategoryGrid from '../components/skills/SkillCategoryGrid';
import SkillFilters from '../components/skills/SkillFilters';
import SkillCard from '../components/skills/SkillCard';
import FeaturedSkills from '../components/skills/FeaturedSkills';
import TrendingSkills from '../components/skills/TrendingSkills';
import RecentlyAddedSkills from '../components/skills/RecentlyAddedSkills';
import CustomSkillModal from '../components/skills/CustomSkillModal';
import './ExploreSkillsPage.css';

const INITIAL_FILTERS = {
  category: '',
  difficulty_level: '',
  verifiedFilter: 'all',
  sort: 'relevance',
  page: 1,
};

export default function ExploreSkillsPage() {
  const navigate = useNavigate();

  const [query, setQuery] = useState('');
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [categories, setCategories] = useState([]);
  const [catalog, setCatalog] = useState({ items: [], total: 0, page: 1, total_pages: 1 });
  const [recentSkills, setRecentSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [savingId, setSavingId] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [toast, setToast] = useState('');

  const loadMetadata = useCallback(async () => {
    try {
      const [cats, newest] = await Promise.all([
        fetchSkillCategories(),
        fetchSkills({ sort: 'newest', limit: 6 }),
      ]);
      setCategories(cats || []);
      setRecentSkills(newest?.items || []);
    } catch {
      // Handled by main catalog error if backend is unreachable
    }
  }, []);

  const loadCatalog = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const params = {
        page: filters.page,
        limit: 9,
        sort: filters.sort,
      };
      if (filters.category) params.category = filters.category;
      if (filters.difficulty_level) params.difficulty_level = filters.difficulty_level;
      if (filters.verifiedFilter === 'verified') params.is_verified = true;
      if (filters.verifiedFilter === 'custom') params.is_custom = true;

      const data = query.trim()
        ? await searchSkills({ ...params, q: query.trim() })
        : await fetchSkills(params);

      setCatalog(data || { items: [], total: 0, page: 1, total_pages: 1 });
    } catch (err) {
      setError(err.message || 'Unable to load skills catalog.');
    } finally {
      setLoading(false);
    }
  }, [filters, query]);

  useEffect(() => {
    loadMetadata();
  }, [loadMetadata]);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadCatalog();
    }, 180);
    return () => clearTimeout(timer);
  }, [loadCatalog]);

  const handleToggleSave = async (skill) => {
    setSavingId(skill.skill_id);
    try {
      if (skill.is_saved) {
        await unsaveSkill(skill.skill_id);
        setToast(`Removed "${skill.name}" from saved skills.`);
      } else {
        await saveSkill(skill.skill_id);
        setToast(`Saved "${skill.name}".`);
      }
      setCatalog((prev) => ({
        ...prev,
        items: prev.items.map((item) =>
          item.skill_id === skill.skill_id ? { ...item, is_saved: !item.is_saved } : item
        ),
      }));
      setRecentSkills((prev) =>
        prev.map((item) =>
          item.skill_id === skill.skill_id ? { ...item, is_saved: !item.is_saved } : item
        )
      );
    } catch (err) {
      setToast(err.message || 'Could not update saved skill.');
    } finally {
      setSavingId('');
    }
  };

  const isFiltering = Boolean(
    query.trim() ||
      filters.category ||
      filters.difficulty_level ||
      filters.verifiedFilter !== 'all'
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Hero Section */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="explore-hero"
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <span className="badge badge-accent">
            <Sparkles size={13} />
            Universal Skill Catalog
          </span>
          <Link
            to="/dashboard/saved-skills"
            className="btn"
            style={{
              backgroundColor: 'rgba(255, 255, 255, 0.14)',
              color: '#FFFFFF',
              border: '1px solid rgba(255, 255, 255, 0.25)',
              padding: '0.45rem 0.9rem',
              fontSize: '0.84rem',
            }}
          >
            <Bookmark size={15} />
            Saved Skills
          </Link>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxWidth: '680px' }}>
          <h1>Discover Skills That Move You Forward</h1>
          <p style={{ color: 'rgba(255, 255, 255, 0.86)', fontSize: '1rem' }}>
            Explore anything you&apos;re curious about, develop new abilities, and learn from people
            who know what you want to know.
          </p>
        </div>

        <SkillSearchBar
          value={query}
          onChange={(val) => {
            setQuery(val);
            setFilters((prev) => ({ ...prev, page: 1 }));
          }}
          onSelectSkill={(skillId) => navigate(`/dashboard/explore/${skillId}`)}
        />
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
            alignItems: 'center',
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

      {/* Categories */}
      <SkillCategoryGrid
        categories={categories}
        selectedCategory={filters.category}
        onSelectCategory={(cat) => setFilters((prev) => ({ ...prev, category: cat, page: 1 }))}
      />

      {/* Search & Filter Controls */}
      <SkillFilters
        categories={categories}
        filters={filters}
        onChange={(patch) => setFilters((prev) => ({ ...prev, ...patch }))}
        onReset={() => {
          setQuery('');
          setFilters(INITIAL_FILTERS);
        }}
      />

      {/* Main Catalog Grid */}
      <section style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <h2 style={{ fontSize: '1.35rem' }}>
            {isFiltering ? `Matching Skills (${catalog.total})` : `All Skills (${catalog.total})`}
          </h2>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ padding: '0.5rem 1rem', fontSize: '0.86rem' }}
            onClick={() => setModalOpen(true)}
          >
            <Plus size={16} />
            Add Custom Skill
          </button>
        </div>

        {loading ? (
          <LoadingState message="Searching universal skill catalog..." />
        ) : error ? (
          <ErrorState title="Could not load skills" message={error} onRetry={loadCatalog} />
        ) : catalog.items.length === 0 ? (
          <EmptyState
            title="No skills matched your search"
            description="Can't find the exact skill you're looking for? Add it to the universal catalog."
            action={
              <button type="button" className="btn btn-primary" onClick={() => setModalOpen(true)}>
                <Plus size={16} />
                Add Custom Skill
              </button>
            }
          />
        ) : (
          <>
            <div className="explore-skills-grid">
              {catalog.items.map((skill) => (
                <SkillCard
                  key={skill.skill_id}
                  skill={skill}
                  onToggleSave={handleToggleSave}
                  savingId={savingId}
                />
              ))}
            </div>

            {catalog.total_pages > 1 && (
              <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '0.75rem', paddingTop: '0.5rem' }}>
                <button
                  type="button"
                  className="btn btn-outline"
                  disabled={catalog.page <= 1}
                  onClick={() => setFilters((prev) => ({ ...prev, page: prev.page - 1 }))}
                >
                  <ChevronLeft size={16} />
                  Previous
                </button>
                <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>
                  Page {catalog.page} of {catalog.total_pages}
                </span>
                <button
                  type="button"
                  className="btn btn-outline"
                  disabled={catalog.page >= catalog.total_pages}
                  onClick={() => setFilters((prev) => ({ ...prev, page: prev.page + 1 }))}
                >
                  Next
                  <ChevronRight size={16} />
                </button>
              </div>
            )}
          </>
        )}
      </section>

      {!isFiltering && (
        <>
          <TrendingSkills
            skills={catalog.items}
            onToggleSave={handleToggleSave}
            savingId={savingId}
          />
          <FeaturedSkills
            skills={catalog.items.filter((s) => s.is_verified).slice(0, 3)}
            onToggleSave={handleToggleSave}
            savingId={savingId}
          />
          <RecentlyAddedSkills
            skills={recentSkills}
            onToggleSave={handleToggleSave}
            savingId={savingId}
          />
        </>
      )}

      {/* Prominent Custom Skill Creation CTA */}
      <section
        className="card"
        style={{
          backgroundColor: 'var(--color-bg-elevated)',
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '1rem',
        }}
      >
        <div>
          <h2 style={{ fontSize: '1.25rem' }}>Can&apos;t find your skill? Add your own</h2>
          <p style={{ color: 'var(--color-text-muted)', fontSize: '0.92rem' }}>
            SkillSwap AI supports any domain—from coding and languages to crafts and life skills.
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setModalOpen(true)}>
          <Plus size={16} />
          Submit Custom Skill
        </button>
      </section>

      {modalOpen && (
        <CustomSkillModal
          categories={categories}
          onClose={() => setModalOpen(false)}
          onCreated={(created) => {
            setModalOpen(false);
            setToast(`"${created.name}" added to the catalog (pending review).`);
            loadCatalog();
            loadMetadata();
          }}
        />
      )}
    </div>
  );
}
