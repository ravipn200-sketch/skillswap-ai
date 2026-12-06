import { motion } from 'framer-motion';

export default function HeroIllustration() {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.96 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5, ease: 'easeOut' }}
      style={{
        width: '100%',
        maxWidth: '480px',
        margin: '0 auto',
      }}
    >
      <svg
        viewBox="0 0 480 400"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        role="img"
        aria-label="SkillSwap AI learning and mentorship illustration"
      >
        <rect x="24" y="28" width="432" height="344" rx="32" fill="#FFFFFF" stroke="#242B28" strokeOpacity="0.08" strokeWidth="2" />
        <circle cx="118" cy="112" r="54" fill="#D9E8C5" />
        <circle cx="364" cy="286" r="64" fill="#E9A58D" fillOpacity="0.45" />

        {/* Central Mentor Card */}
        <rect x="74" y="88" width="212" height="128" rx="20" fill="#173F3A" />
        <circle cx="114" cy="132" r="20" fill="#D9E8C5" />
        <path d="M104 132L111 139L125 125" stroke="#173F3A" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
        <rect x="146" y="118" width="112" height="12" rx="6" fill="#FFFFFF" fillOpacity="0.9" />
        <rect x="146" y="140" width="84" height="10" rx="5" fill="#D9E8C5" fillOpacity="0.75" />
        <rect x="94" y="172" width="172" height="22" rx="11" fill="#FFFFFF" fillOpacity="0.14" />

        {/* Skill Exchange Card */}
        <rect x="206" y="184" width="212" height="126" rx="20" fill="#FAF7F2" stroke="#173F3A" strokeWidth="2" />
        <rect x="228" y="208" width="76" height="26" rx="13" fill="#E9A58D" />
        <rect x="312" y="208" width="82" height="26" rx="13" fill="#D9E8C5" />
        <rect x="228" y="248" width="166" height="12" rx="6" fill="#242B28" fillOpacity="0.78" />
        <rect x="228" y="268" width="124" height="10" rx="5" fill="#242B28" fillOpacity="0.35" />

        {/* Connecting Spark */}
        <circle cx="240" cy="184" r="18" fill="#E9A58D" stroke="#FFFFFF" strokeWidth="4" />
        <path d="M240 175V193M231 184H249" stroke="#173F3A" strokeWidth="2.5" strokeLinecap="round" />
      </svg>
    </motion.div>
  );
}
