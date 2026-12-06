export const INTEREST_CATEGORIES = [
  'Technology',
  'Business',
  'Creative Arts',
  'Languages',
  'Academic Subjects',
  'Practical Skills',
  'Personal Development',
  'Professional Development',
  'Health and Wellness',
  'Other',
];

export const POPULAR_SKILLS = [
  { name: 'Python Programming', category: 'Technology' },
  { name: 'React & Frontend Development', category: 'Technology' },
  { name: 'Data Science & Machine Learning', category: 'Technology' },
  { name: 'UI/UX Design', category: 'Creative Arts' },
  { name: 'Digital Marketing', category: 'Business' },
  { name: 'Product Management', category: 'Business' },
  { name: 'Public Speaking', category: 'Professional Development' },
  { name: 'Graphic Design', category: 'Creative Arts' },
  { name: 'Guitar & Music Theory', category: 'Creative Arts' },
  { name: 'Photography', category: 'Creative Arts' },
  { name: 'Financial Literacy', category: 'Personal Development' },
  { name: 'Yoga & Mindfulness', category: 'Health and Wellness' },
  { name: 'Mathematics & Calculus', category: 'Academic Subjects' },
  { name: 'Spoken English', category: 'Languages' },
  { name: 'Culinary & Baking', category: 'Practical Skills' },
];

export const PROFICIENCY_LEVELS = ['Beginner', 'Intermediate', 'Advanced', 'Expert'];

export const LEARNER_TARGET_LEVELS = ['Beginner', 'Intermediate', 'Advanced'];

export const PRIORITY_LEVELS = ['High', 'Medium', 'Low'];

export const LEARNING_DURATIONS = [
  '2-4 weeks',
  '4-8 weeks',
  '2-3 months',
  '3-6 months',
  'Ongoing',
];

export const LANGUAGE_OPTIONS = [
  'English',
  'Kannada',
  'Hindi',
  'Tamil',
  'Telugu',
  'Malayalam',
  'Marathi',
  'French',
  'Spanish',
  'Other',
];

export const LANGUAGE_PROFICIENCY = [
  'Native / Bilingual',
  'Fluent',
  'Conversational',
  'Basic',
];

export const DAYS_OF_WEEK = [
  'Monday',
  'Tuesday',
  'Wednesday',
  'Thursday',
  'Friday',
  'Saturday',
  'Sunday',
];

export const TIME_SLOTS = [
  'Early Morning (6 AM - 9 AM)',
  'Morning (9 AM - 12 PM)',
  'Afternoon (12 PM - 4 PM)',
  'Evening (4 PM - 8 PM)',
  'Night (8 PM - 11 PM)',
];

export const SESSION_DURATIONS = [
  '30 minutes',
  '45 minutes',
  '60 minutes',
  '90 minutes',
];

export const LEARNING_FORMATS = [
  'Online one-to-one',
  'Online group',
  'In-person',
  'Self-paced courses',
  'Live instructor-led courses',
  'Peer learning',
  'Mentorship',
];

export function getCommonTimezones() {
  try {
    if (typeof Intl !== 'undefined' && typeof Intl.supportedValuesOf === 'function') {
      return Intl.supportedValuesOf('timeZone');
    }
  } catch {
    // Fallback below
  }
  return [
    'UTC',
    'Asia/Kolkata',
    'America/New_York',
    'America/Los_Angeles',
    'Europe/London',
    'Europe/Berlin',
    'Asia/Tokyo',
    'Australia/Sydney',
  ];
}
