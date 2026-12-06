export default function SkillFilters({
  categories = [],
  filters,
  onChange,
  onReset,
}) {
  return (
    <div
      className="card"
      style={{
        padding: '1rem 1.25rem',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
        gap: '0.85rem',
        alignItems: 'end',
      }}
    >
      <div className="form-field">
        <label htmlFor="filter-category" className="form-label">
          Category
        </label>
        <select
          id="filter-category"
          className="form-input"
          value={filters.category}
          onChange={(e) => onChange({ category: e.target.value, page: 1 })}
        >
          <option value="">All Categories</option>
          {categories.map((cat) => (
            <option key={cat.slug} value={cat.name}>
              {cat.name}
            </option>
          ))}
        </select>
      </div>

      <div className="form-field">
        <label htmlFor="filter-difficulty" className="form-label">
          Difficulty
        </label>
        <select
          id="filter-difficulty"
          className="form-input"
          value={filters.difficulty_level}
          onChange={(e) => onChange({ difficulty_level: e.target.value, page: 1 })}
        >
          <option value="">All Levels</option>
          <option value="Beginner">Beginner</option>
          <option value="Intermediate">Intermediate</option>
          <option value="Advanced">Advanced</option>
          <option value="All Levels">All Levels</option>
        </select>
      </div>

      <div className="form-field">
        <label htmlFor="filter-type" className="form-label">
          Catalog Source
        </label>
        <select
          id="filter-type"
          className="form-input"
          value={filters.verifiedFilter}
          onChange={(e) => onChange({ verifiedFilter: e.target.value, page: 1 })}
        >
          <option value="all">All Skills</option>
          <option value="verified">Verified Only</option>
          <option value="custom">Custom Submissions</option>
        </select>
      </div>

      <div className="form-field">
        <label htmlFor="filter-sort" className="form-label">
          Sort by
        </label>
        <select
          id="filter-sort"
          className="form-input"
          value={filters.sort}
          onChange={(e) => onChange({ sort: e.target.value, page: 1 })}
        >
          <option value="relevance">Relevance</option>
          <option value="newest">Newest</option>
          <option value="popularity">Popularity</option>
        </select>
      </div>

      <button type="button" className="btn btn-outline" onClick={onReset}>
        Reset Filters
      </button>
    </div>
  );
}
