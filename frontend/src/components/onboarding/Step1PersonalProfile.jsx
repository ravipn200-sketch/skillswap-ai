import { Camera, Trash2, User } from 'lucide-react';

function resizeImageToDataUrl(file, maxSize = 320) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const scale = Math.min(1, maxSize / Math.max(img.width, img.height));
        const width = Math.round(img.width * scale);
        const height = Math.round(img.height * scale);
        const canvas = document.createElement('canvas');
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, width, height);
        resolve(canvas.toDataURL('image/jpeg', 0.82));
      };
      img.onerror = () => reject(new Error('Could not process image file.'));
      img.src = reader.result;
    };
    reader.onerror = () => reject(new Error('Could not read image file.'));
    reader.readAsDataURL(file);
  });
}

export default function Step1PersonalProfile({ data, onChange }) {
  const handleFileChange = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!file.type.startsWith('image/')) return;
    try {
      const dataUrl = await resizeImageToDataUrl(file);
      onChange({ profile_image: dataUrl });
    } catch {
      // Ignore invalid image decode
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>Tell us about yourself</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          This helps mentors and peers get to know you before a skill exchange.
        </p>
      </div>

      {/* Profile Photo Upload */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', flexWrap: 'wrap' }}>
        <div
          style={{
            width: '84px',
            height: '84px',
            borderRadius: '50%',
            backgroundColor: 'var(--color-accent)',
            border: '2px solid var(--color-primary)',
            overflow: 'hidden',
            display: 'grid',
            placeItems: 'center',
            color: 'var(--color-primary)',
            flexShrink: 0,
          }}
        >
          {data.profile_image ? (
            <img
              src={data.profile_image}
              alt="Profile preview"
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          ) : (
            <User size={34} />
          )}
        </div>

        <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
          <label className="btn btn-outline" style={{ cursor: 'pointer' }}>
            <Camera size={16} />
            Upload photo
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
          </label>
          {data.profile_image && (
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => onChange({ profile_image: null })}
            >
              <Trash2 size={16} />
              Remove
            </button>
          )}
        </div>
      </div>

      <div className="form-field">
        <label htmlFor="onb-full-name" className="form-label">
          Full name *
        </label>
        <input
          id="onb-full-name"
          type="text"
          className="form-input"
          value={data.full_name}
          onChange={(e) => onChange({ full_name: e.target.value })}
          placeholder="Your full name"
        />
      </div>

      <div className="form-field">
        <label htmlFor="onb-bio" className="form-label">
          Short biography *
        </label>
        <textarea
          id="onb-bio"
          rows={3}
          className="form-input"
          value={data.biography}
          onChange={(e) => onChange({ biography: e.target.value })}
          placeholder="Share what excites you about learning and teaching..."
          maxLength={600}
        />
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '1rem',
        }}
      >
        <div className="form-field">
          <label htmlFor="onb-country" className="form-label">
            Country *
          </label>
          <input
            id="onb-country"
            type="text"
            className="form-input"
            value={data.country}
            onChange={(e) => onChange({ country: e.target.value })}
            placeholder="e.g., India"
          />
        </div>

        <div className="form-field">
          <label htmlFor="onb-city" className="form-label">
            City (optional)
          </label>
          <input
            id="onb-city"
            type="text"
            className="form-input"
            value={data.city}
            onChange={(e) => onChange({ city: e.target.value })}
            placeholder="e.g., Bengaluru"
          />
        </div>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '1rem',
        }}
      >
        <div className="form-field">
          <label htmlFor="onb-education" className="form-label">
            Education (optional)
          </label>
          <input
            id="onb-education"
            type="text"
            className="form-input"
            value={data.education}
            onChange={(e) => onChange({ education: e.target.value })}
            placeholder="e.g., B.Tech Computer Science"
          />
        </div>

        <div className="form-field">
          <label htmlFor="onb-profession" className="form-label">
            Profession (optional)
          </label>
          <input
            id="onb-profession"
            type="text"
            className="form-input"
            value={data.profession}
            onChange={(e) => onChange({ profession: e.target.value })}
            placeholder="e.g., Product Designer / Student"
          />
        </div>
      </div>
    </div>
  );
}
