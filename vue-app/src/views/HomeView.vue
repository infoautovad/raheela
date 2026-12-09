<script setup>
import ThemeToggle from '@/components/ThemeToggle.vue'
const features = [
  { icon: 'mdi-magnify', title: 'Smart job search', text: 'Filter by skills, salary, level and job type.' },
  { icon: 'mdi-file-check', title: 'Resume scoring', text: 'Get a score out of 100 with clear strengths and gaps.' },
  { icon: 'mdi-lightning-bolt', title: 'ATS optimization', text: 'Rewrite weak lines and add the keywords recruiters search for.' },
  { icon: 'mdi-auto-fix', title: 'Match percentages', text: 'See how well every job fits your profile.' },
  { icon: 'mdi-robot', title: 'Application assistant', text: 'Cover letters, recruiter messages and interview questions.' },
  { icon: 'mdi-chart-line', title: 'Application tracker', text: 'Keep every application and status in one place.' },
]

const steps = [
  { n: '01', title: 'Upload', text: 'Add your PDF or DOCX resume.' },
  { n: '02', title: 'Analyze', text: 'See your score, skills and missing keywords.' },
  { n: '03', title: 'Optimize', text: 'Apply AI rewrites tuned to a job description.' },
  { n: '04', title: 'Apply', text: 'Send your application and track the result.' },
]

const stats = [
  { value: '50k+', label: 'jobs indexed' },
  { value: '12k', label: 'resumes optimized' },
  { value: '2.4x', label: 'more interviews' },
  { value: '4.8/5', label: 'user rating' },
]

const stories = [
  { quote: 'My resume score went from 61 to 85 in one evening. Two interview calls followed that week.', name: 'Priya S., Data Analyst' },
  { quote: 'The match percentage saved me from applying to roles that were never a fit.', name: 'Rahul M., Software Engineer' },
  { quote: 'Interview questions for each job made my preparation far more focused.', name: 'Sneha K., Fresher' },
]

const preview = [
  { title: 'Python Backend Developer', meta: 'Nimbus Labs · Hyderabad', match: 77 },
  { title: 'Machine Learning Engineer', meta: 'Kiteworks AI · Bengaluru', match: 58 },
  { title: 'Frontend Developer', meta: 'Brightpath · Vijayawada', match: 40 },
]
</script>

<template>
  <v-main class="marketing">
    <header class="site-header">
      <router-link to="/" class="brand-lockup">
        <v-icon color="accent">mdi-brain</v-icon>
        CareerAI
      </router-link>
      <nav class="site-nav" aria-label="Page">
        <a class="nav-link" href="#features">Features</a>
        <a class="nav-link" href="#how">How it works</a>
        <a class="nav-link" href="#stories">Stories</a>
      </nav>
      <div class="site-actions">
        <ThemeToggle />
        <router-link class="nav-ghost" to="/login">Log in</router-link>
        <router-link class="nav-cta" to="/register">Get started</router-link>
      </div>
    </header>

    <section class="hero">
      <div class="hero-copy">
        <div class="eyebrow"><span class="pulse" /> AI career workspace</div>
        <h1>Find the role that actually fits.</h1>
        <p>
          CareerAI reads your resume, scores it, tunes it for applicant tracking systems, and lines up jobs by how well they match you.
        </p>
        <div class="hero-actions">
          <router-link class="hero-cta" to="/register">Get started</router-link>
          <router-link class="hero-ghost" to="/jobs">Explore jobs</router-link>
        </div>
      </div>
      <div class="orbit" aria-hidden="true">
        <div class="orbit-kicker">
          <span class="d-inline-flex align-center ga-2"><span class="pulse" /> Live matches</span>
          <span>Today</span>
        </div>
        <article v-for="job in preview" :key="job.title" class="orbit-job">
          <div class="orbit-row">
            <strong>{{ job.title }}</strong>
            <span>{{ job.match }}%</span>
          </div>
          <span>{{ job.meta }}</span>
          <div class="meter"><i :style="{ width: `${job.match}%` }" /></div>
        </article>
      </div>
    </section>

    <section id="features" class="band">
      <h2>Everything between search and offer</h2>
      <div class="feature-grid">
        <article v-for="feature in features" :key="feature.title" class="glass">
          <div class="feature-icon">
            <v-icon color="accent" size="22">{{ feature.icon }}</v-icon>
          </div>
          <h3>{{ feature.title }}</h3>
          <p>{{ feature.text }}</p>
        </article>
      </div>
    </section>

    <section id="how" class="band">
      <h2>How it works</h2>
      <div class="step-grid">
        <article v-for="step in steps" :key="step.n" class="glass">
          <div class="step-index">{{ step.n }}</div>
          <h3>{{ step.title }}</h3>
          <p>{{ step.text }}</p>
        </article>
      </div>
    </section>

    <section class="band">
      <div class="stat-grid">
        <article v-for="stat in stats" :key="stat.label">
          <strong>{{ stat.value }}</strong>
          <span>{{ stat.label }}</span>
        </article>
      </div>
    </section>

    <section id="stories" class="band">
      <h2>What job seekers say</h2>
      <div class="story-grid">
        <article v-for="story in stories" :key="story.name" class="glass">
          <blockquote>"{{ story.quote }}"</blockquote>
          <footer>{{ story.name }}</footer>
        </article>
      </div>
    </section>

    <footer class="site-footer">
      <div>
        <router-link to="/" class="brand-lockup">
          <v-icon color="accent">mdi-brain</v-icon>
          CareerAI
        </router-link>
        <p>hello@careerai.example · +91 98765 43210</p>
      </div>
      <div class="socials">
        <a href="#" aria-label="LinkedIn"><v-icon size="18">mdi-linkedin</v-icon></a>
        <a href="#" aria-label="X"><v-icon size="18">mdi-twitter</v-icon></a>
        <a href="#" aria-label="GitHub"><v-icon size="18">mdi-github</v-icon></a>
      </div>
    </footer>
  </v-main>
</template>
