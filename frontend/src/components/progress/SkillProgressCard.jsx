import React, { useState } from 'react';
import { Award, CheckCircle2, Edit3, ShieldCheck } from 'lucide-react';

const LEVELS = ['beginner', 'intermediate', 'advanced', 'expert'];

export default function SkillProgressCard({ skill, onUpdateProficiency }) {
  const [editing, setEditing] = useState(false);
  const [selectedLevel, setSelectedLevel] = useState(
    skill.current_self_reported_proficiency || 'beginner'
  );
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    try {
      await onUpdateProficiency({
        skill_id: skill.skill_id,
        current_proficiency: selectedLevel,
        target_proficiency: skill.target_proficiency,
      });
      setEditing(false);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-base font-bold text-[#173F3A]">{skill.skill_name}</h3>
          {skill.related_goal && (
            <p className="mt-0.5 text-xs text-[#242B28]/70">
              Goal: {skill.related_goal}
            </p>
          )}
        </div>
        <button
          type="button"
          onClick={() => setEditing((v) => !v)}
          className="inline-flex items-center gap-1 rounded-lg border border-[#242B28]/15 px-2.5 py-1 text-xs font-medium text-[#173F3A] hover:bg-[#F5F0E8]"
        >
          <Edit3 className="h-3 w-3" />
          Update
        </button>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
        <div className="rounded-xl bg-[#F5F0E8]/60 p-3">
          <span className="text-[#242B28]/60">Self-Reported</span>
          <p className="mt-0.5 font-semibold capitalize text-[#173F3A]">
            {skill.current_self_reported_proficiency}
          </p>
        </div>

        <div className="rounded-xl bg-[#D9E8C5]/45 p-3">
          <span className="inline-flex items-center gap-1 text-[#242B28]/60">
            <ShieldCheck className="h-3.5 w-3.5 text-[#173F3A]" />
            Assessment-Supported
          </span>
          <p className="mt-0.5 font-semibold capitalize text-[#173F3A]">
            {skill.assessment_supported_proficiency || 'Not yet verified'}
          </p>
        </div>

        <div className="rounded-xl bg-[#F5F0E8]/60 p-3">
          <span className="text-[#242B28]/60">Target Level</span>
          <p className="mt-0.5 font-semibold capitalize text-[#173F3A]">
            {skill.target_proficiency}
          </p>
        </div>

        <div className="rounded-xl bg-[#F5F0E8]/60 p-3">
          <span className="text-[#242B28]/60">Recorded Duration</span>
          <p className="mt-0.5 font-semibold text-[#173F3A]">
            {skill.learning_hours} hrs ({skill.learning_minutes} min)
          </p>
        </div>
      </div>

      {editing && (
        <div className="mt-3 flex items-center gap-2 rounded-xl border border-[#173F3A]/20 bg-[#F5F0E8]/40 p-3">
          <select
            value={selectedLevel}
            onChange={(e) => setSelectedLevel(e.target.value)}
            className="flex-1 rounded-lg border border-[#242B28]/15 bg-white px-2.5 py-1.5 text-xs capitalize focus:border-[#173F3A] focus:outline-none"
          >
            {LEVELS.map((lvl) => (
              <option key={lvl} value={lvl}>
                {lvl}
              </option>
            ))}
          </select>
          <button
            type="button"
            disabled={saving}
            onClick={handleSave}
            className="rounded-lg bg-[#173F3A] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#173F3A]/90 disabled:opacity-50"
          >
            {saving ? 'Saving...' : 'Save'}
          </button>
        </div>
      )}

      <div className="mt-3 flex items-center justify-between text-xs text-[#242B28]/70">
        <span className="inline-flex items-center gap-1">
          <CheckCircle2 className="h-3.5 w-3.5 text-[#173F3A]" />
          {skill.completed_milestones} milestones
        </span>
        <span className="inline-flex items-center gap-1">
          <Award className="h-3.5 w-3.5 text-[#E9A58D]" />
          {(skill.evidence || []).length} verified evidence items
        </span>
      </div>

      {skill.suggested_next_steps?.length > 0 && (
        <div className="mt-3 border-t border-[#F5F0E8] pt-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-[#242B28]/55">
            Next Steps
          </p>
          <ul className="mt-1 space-y-1 text-xs text-[#242B28]/80">
            {skill.suggested_next_steps.slice(0, 2).map((step, idx) => (
              <li key={idx}>• {step}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
