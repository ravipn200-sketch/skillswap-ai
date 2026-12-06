import {
  BookOpen,
  Briefcase,
  Code2,
  Compass,
  Dumbbell,
  FlaskConical,
  Globe,
  Hammer,
  Music,
  Palette,
  Sparkles,
  TrendingUp,
} from 'lucide-react';

const ICON_MAP = {
  Technology: Code2,
  'Business & Finance': Briefcase,
  'Creative Arts & Design': Palette,
  Languages: Globe,
  'Academic Subjects': BookOpen,
  'Practical & Life Skills': Hammer,
  'Professional Development': TrendingUp,
  'Personal Development': Sparkles,
  'Sports & Fitness': Dumbbell,
  'Science & Research': FlaskConical,
  'Music & Performing Arts': Music,
  'Other & Custom Skills': Compass,
};

export default function SkillCategoryGrid({
  categories = [],
  selectedCategory,
  onSelectCategory,
}) {
  return (
    <section style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <h2 style={{ fontSize: '1.35rem' }}>Browse by Category</h2>
          <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
            Explore 12 universal domains—from coding and finance to languages and life skills.
          </p>
        </div>
        {selectedCategory && (
          <button
            type="button"
            className="btn btn-outline"
            style={{ padding: '0.45rem 0.9rem', fontSize: '0.84rem' }}
            onClick={() => onSelectCategory('')}
          >
            All Categories
          </button>
        )}
      </div>

      <div className="explore-category-grid">
        {categories.map((cat) => {
          const Icon = ICON_MAP[cat.name] || Compass;
          const active = selectedCategory === cat.name;
          return (
            <button
              key={cat.slug}
              type="button"
              onClick={() => onSelectCategory(active ? '' : cat.name)}
              className="card card-interactive"
              style={{
                textAlign: 'left',
                cursor: 'pointer',
                padding: '1.1rem',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.55rem',
                border: active
                  ? '2px solid var(--color-primary)'
                  : '1px solid var(--color-border)',
                backgroundColor: active ? 'var(--color-accent)' : 'var(--color-surface)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div
                  style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '11px',
                    backgroundColor: active ? 'var(--color-primary)' : 'var(--color-primary-soft)',
                    color: active ? '#FFFFFF' : 'var(--color-primary)',
                    display: 'grid',
                    placeItems: 'center',
                  }}
                >
                  <Icon size={19} />
                </div>
                {cat.skill_count > 0 && (
                  <span className="badge badge-secondary">{cat.skill_count} skills</span>
                )}
              </div>

              <strong style={{ fontSize: '0.98rem', color: 'var(--color-primary)' }}>
                {cat.name}
              </strong>
              <span style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
                {cat.description}
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
