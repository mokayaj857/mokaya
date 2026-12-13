import React, { useState, useEffect, useRef } from 'react';
import { personalInfo } from '../data/portfolioData';
import { Trophy, ExternalLink, MapPin, Calendar } from 'lucide-react';
import { sound } from '../utils/sound';
import { fetchMilestones } from '../api/portfolioApi';

function MilestoneLedgerRow({ item, index }) {
  const rowRef = useRef(null);

  const handleMouseMove = (e) => {
    const el = rowRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    el.style.setProperty('--mx', `${e.clientX - rect.left}px`);
    el.style.setProperty('--my', `${e.clientY - rect.top}px`);
  };

  return (
    <article
      ref={rowRef}
      onMouseMove={handleMouseMove}
      className={`ledger-row-card ${item.featured ? 'ledger-lead-card' : ''} tier-${item.rankTier || 'gold'}`}
    >
      <div className="ledger-spotlight" aria-hidden="true" />

      {/* Timeline Marker Column */}
      <div className="ledger-timeline-col">
        <span className="ledger-index mono">{String(index + 1).padStart(2, '0')}</span>
        <span className={`ledger-node-dot tier-${item.rankTier || 'gold'}`} />
        <span className="ledger-date-col mono">{item.dateLabel}</span>
      </div>

      {/* Main Content */}
      <div className="ledger-body-col">
        <div className="ledger-top-line">
          <span className={`milestone-rank-pill mono tier-${item.rankTier || 'gold'}`}>
            <Trophy size={11} />
            <span>{item.badge}</span>
          </span>
          <span className="ledger-org-chip mono">
            <MapPin size={11} />
            <span>{item.organization}</span>
          </span>
          <span className="ledger-mobile-date mono">
            <Calendar size={10} />
            <span>{item.dateLabel}</span>
          </span>
        </div>

        <h3 className="ledger-title">{item.title}</h3>
        <div className="ledger-project-name mono">{item.project}</div>
        <p className="ledger-desc">{item.description}</p>
      </div>

      {/* Verification Links */}
      {item.links && item.links.length > 0 && (
        <div className="ledger-links-col">
          {item.links.map((lnk, idx) => (
            <a
              key={idx}
              href={lnk.url}
              target="_blank"
              rel="noreferrer"
              className="milestone-proof-link mono"
              onClick={() => sound.playClick()}
            >
              <span>{lnk.label}</span>
              <ExternalLink size={11} />
            </a>
          ))}
        </div>
      )}
    </article>
  );
}

export default function Milestones() {
  const [filter, setFilter] = useState('all');
  const [milestones, setMilestones] = useState(personalInfo.highlights);

  useEffect(() => {
    let active = true;
    fetchMilestones({ page_size: 50 })
      .then((data) => {
        const results = Array.isArray(data) ? data : data?.results;
        if (!active || !Array.isArray(results) || results.length === 0) return;
        setMilestones(
          results.map((m) => ({
            id: m.slug,
            title: m.title,
            project: m.project_name,
            organization: m.organization,
            badge: m.badge,
            rankTier: m.rank_tier,
            domain: m.domain,
            dateLabel: m.date_label,
            featured: m.featured,
            description: m.description,
            links: (m.links || []).map((l) => ({ label: l.label, url: l.url })),
          }))
        );
      })
      .catch(() => {
        // Fallback smoothly to static milestones when backend is offline
      });
    return () => {
      active = false;
    };
  }, []);

  const filterTabs = [
    { id: 'all', label: `All (${milestones.length})` },
    { id: 'ai', label: 'AI & Vision' },
    { id: 'blockchain', label: 'Blockchain' },
    { id: 'connectivity', label: 'IoT & Connectivity' }
  ];

  const filteredMilestones =
    filter === 'all' ? milestones : milestones.filter((m) => m.domain === filter);

  return (
    <section className="section-block milestones-spotlight-section" id="milestones">
      {/* Section Header */}
      <div className="milestones-simple-header">
        <div className="section-header" style={{ marginBottom: 0 }}>
          <span className="section-badge milestone-gold-badge mono">
            <Trophy size={12} />
            <span>MILESTONES &amp; DISTINCTIONS</span>
          </span>
          <h2 className="section-title">Awards &amp; Recognition</h2>
          <p className="section-desc">
            Honors across IEEE connectivity challenges, AI systems, Web3 protocols, and IoT engineering.
          </p>
        </div>

        {/* Clean Filter Tabs */}
        <div className="compact-filters-track milestones-filter-row">
          {filterTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`filter-chip mono ${filter === tab.id ? 'active' : ''}`}
              onClick={() => {
                sound.playTick();
                setFilter(tab.id);
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Chronological Honor Ledger */}
      <div className="milestones-ledger-rail">
        {filteredMilestones.map((item, idx) => (
          <MilestoneLedgerRow key={item.id} item={item} index={idx} />
        ))}
      </div>
    </section>
  );
}
