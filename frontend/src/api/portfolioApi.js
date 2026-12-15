/**
 * Portfolio Backend API Client
 * Connects the existing React + Vite frontend to the Django REST Framework API.
 */

const DEFAULT_API_BASE_URL = 'https://mokaya-rdqp.onrender.com/api/v1';

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
).replace(/\/+$/, '');

export class PortfolioApiError extends Error {
  constructor(message, { status = 0, fieldErrors = null, detail = null } = {}) {
    super(message);
    this.name = 'PortfolioApiError';
    this.status = status;
    this.fieldErrors = fieldErrors;
    this.detail = detail;
  }
}

async function request(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  const response = await fetch(url, {
    headers: {
      Accept: 'application/json',
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...options.headers,
    },
    ...options,
  });

  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json') ? await response.json() : null;

  if (!response.ok) {
    if (response.status === 429) {
      throw new PortfolioApiError(
        'Too many requests. Please wait a moment before trying again.',
        { status: 429, detail: data?.detail || null }
      );
    }

    if (response.status === 400 && data && typeof data === 'object') {
      const firstField = Object.keys(data)[0];
      const firstMessage = Array.isArray(data[firstField])
        ? data[firstField][0]
        : String(data[firstField]);
      throw new PortfolioApiError(firstMessage || 'Validation failed.', {
        status: 400,
        fieldErrors: data,
      });
    }

    throw new PortfolioApiError(
      data?.detail || `Request failed with status ${response.status}.`,
      { status: response.status, detail: data?.detail || null }
    );
  }

  return data;
}

function buildQuery(params = {}) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, val]) => {
    if (val !== undefined && val !== null && val !== '') {
      search.set(key, String(val));
    }
  });
  const qs = search.toString();
  return qs ? `?${qs}` : '';
}

export async function fetchProjects(params = {}) {
  return request(`/projects/${buildQuery(params)}`);
}

export async function fetchProjectBySlug(slug) {
  return request(`/projects/${encodeURIComponent(slug)}/`);
}

export async function fetchSkillCategories() {
  return request('/skills/categories/');
}

export async function fetchSkills(params = {}) {
  return request(`/skills/${buildQuery(params)}`);
}

export async function fetchMilestones(params = {}) {
  return request(`/experience/milestones/${buildQuery(params)}`);
}

export async function fetchExperience(params = {}) {
  return request(`/experience/roles/${buildQuery(params)}`);
}

export async function fetchEducation(params = {}) {
  return request(`/education/degrees/${buildQuery(params)}`);
}

export async function fetchSocialChannels() {
  return request('/contact/socials/');
}

/**
 * Submit an inquiry to POST /api/v1/contact/messages/.
 * Note: keep `website` empty (anti-spam honeypot field).
 */
export async function submitContactMessage({ name, email, subject = '', message, website = '' }) {
  return request('/contact/messages/', {
    method: 'POST',
    body: JSON.stringify({ name, email, subject, message, website }),
  });
}
