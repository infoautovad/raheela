export const NAV = [
  { to: '/dashboard', title: 'Dashboard', icon: 'mdi-view-dashboard' },
  { to: '/jobs', title: 'Find Jobs', icon: 'mdi-magnify' },
  { to: '/recommendations', title: 'Recommended Jobs', icon: 'mdi-auto-fix' },
  { to: '/upload-resume', title: 'Upload Resume', icon: 'mdi-cloud-upload' },
  { to: '/resume-analysis', title: 'Resume Analysis', icon: 'mdi-chart-pie' },
  { to: '/resume-optimization', title: 'Resume Optimization', icon: 'mdi-lightning-bolt' },
  { to: '/assistant', title: 'Application Assistant', icon: 'mdi-robot' },
  { to: '/applications', title: 'My Applications', icon: 'mdi-briefcase' },
  { to: '/profile', title: 'My Profile', icon: 'mdi-account' },
  { to: '/settings', title: 'Settings', icon: 'mdi-cog' },
]

export const STATUSES = ['Applied', 'Under Review', 'Shortlisted', 'Rejected']

export const STATUS_COLORS = {
  Applied: 'info',
  'Under Review': 'warning',
  Shortlisted: 'success',
  Rejected: 'error',
}
