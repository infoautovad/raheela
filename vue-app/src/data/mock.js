/** Demo data used only when a Flask endpoint at /api is unreachable. */
export const JOBS = [
  { id: 1, company: 'Nimbus Labs', title: 'Python Backend Developer', salary: '₹8–12 LPA', min: 8, location: 'Hyderabad', type: 'Full-time', level: 'Junior', skills: ['Python', 'Flask', 'SQL'], match: 94 },
  { id: 2, company: 'Finlytics', title: 'Data Analyst Intern', salary: '₹25k/month', min: 3, location: 'Remote', type: 'Internship', level: 'Fresher', skills: ['SQL', 'Excel', 'Power BI'], match: 88 },
  { id: 3, company: 'Kiteworks AI', title: 'Machine Learning Engineer', salary: '₹14–20 LPA', min: 14, location: 'Bengaluru', type: 'Full-time', level: 'Mid', skills: ['Python', 'TensorFlow', 'MLOps'], match: 81 },
  { id: 4, company: 'Brightpath', title: 'Frontend Developer', salary: '₹6–10 LPA', min: 6, location: 'Vijayawada', type: 'Full-time', level: 'Junior', skills: ['JavaScript', 'React', 'CSS'], match: 76 },
  { id: 5, company: 'CloudNest', title: 'DevOps Engineer', salary: '₹12–18 LPA', min: 12, location: 'Remote', type: 'Remote', level: 'Mid', skills: ['Docker', 'AWS', 'CI/CD'], match: 69 },
  { id: 6, company: 'EduSpark', title: 'QA Engineer (Part-time)', salary: '₹30k/month', min: 3, location: 'Chennai', type: 'Part-time', level: 'Junior', skills: ['Selenium', 'Testing', 'Python'], match: 64 },
]

export const APPS = [
  { id: 1, title: 'Python Backend Developer', company: 'Nimbus Labs', date: '2026-12-01', status: 'Under Review' },
  { id: 2, title: 'Data Analyst Intern', company: 'Finlytics', date: '2026-11-27', status: 'Shortlisted' },
  { id: 3, title: 'Frontend Developer', company: 'Brightpath', date: '2026-11-20', status: 'Applied' },
  { id: 4, title: 'DevOps Engineer', company: 'CloudNest', date: '2026-11-12', status: 'Rejected' },
]

export const RESUME = {
  score: 82,
  ats: 76,
  jd: 68,
  skills: ['Python', 'Flask', 'SQL', 'Git', 'REST APIs'],
  education: 'B.Tech Computer Science, 2024',
  strengths: ['Clear project descriptions', 'Relevant backend skills', 'Good education section'],
  weaknesses: ['No measurable results', 'Summary is generic', 'Missing certifications'],
  missing: ['Docker', 'AWS', 'Unit Testing'],
  tips: [
    'Add numbers to each project (users, speed, accuracy).',
    'Rewrite the summary for one target role.',
    'List Docker and testing experience if you have it.',
  ],
  keywords: ['Add "REST API design"', 'Add "CI/CD"', 'Replace "worked on" with "built"'],
  grammar: ['"Responsible for developing" → "Developed"', 'Use consistent tense in experience bullets'],
  before: 'Responsible for working on a web app using Python. Helped the team with database tasks.',
  after: 'Built a Flask web app serving 2,000+ users; designed SQL schemas and cut report queries from 4s to 0.8s.',
}

export const MOCK = {
  jobs: JOBS,
  recommendations: JOBS,
  applications: APPS,
  'analyze-resume': RESUME,
  'optimize-resume': RESUME,
  dashboard: {
    name: 'Aarav',
    completion: 78,
    total: 1248,
    applied: 14,
    saved: 9,
    score: 82,
    status: { Applied: 6, 'Under Review': 4, Shortlisted: 3, Rejected: 1 },
  },
}
