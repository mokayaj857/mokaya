import React, { useState, useEffect } from 'react';
import { personalInfo } from '../data/portfolioData';
import { Trophy, ExternalLink, Maximize2, X, Radio, Calendar, MapPin } from 'lucide-react';
import { sound } from '../utils/sound';

export default function Milestones() {
  const [filter, setFilter] = useState('all');
  const [activePhoto, setActivePhoto] = useState(null);

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape' && activePhoto) {
        sound.playClick();
        setActivePhoto(null);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [activePhoto]);

  const milestones = personalInfo.highlights;

  const filterTabs = [
    { id: 'all', label: `All Awards (${milestones.length})` },
    { id: 'ai', label: 'AI & Computer Vision' },
    { id: 'blockchain', label: 'Blockchain & Web3' },
    { id: 'connectivity', label: 'IoT & Connectivity' }
  ];

  const filteredMilestones =
    filter === 'all' ? milestones : milestones.filter((m) => m.domain === filter);

  const openPhoto = (item) => {
    if (!item?.image) return;
    sound.playClick();
    setActivePhoto(item);
  };

  return (
    <section className="section-block milestones-spotlight-section" id="milestones">
      {/* Highlighted Header & Telemetry Ribbon */}
      <div className="milestones-banner-header">
        <div className="section-header" style={{ marginBottom: 0 }}>
          <div className="section-badge-row">
            <span className="section-badge milestone-gold-badge mono">
              <Trophy size={12} />
              <span>MILESTONES &amp; DISTINCTIONS</span>
            </span>
            <span className="milestone-summary-chip mono">
              8 Verified Hackathon &amp; Challenge Wins (2023 – 2026)
            </span>
          </div>
          <h2 className="section-title">Awards, Hackathons &amp; Recognition</h2>
          <p className="section-desc">
            Verified competitive engineering wins across IEEE connectivity challenges, AI systems, blockchain protocols, and smart-city IoT hardware.
          </p>
        </div>

        {/* Category Filter Tabs */}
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

      {/* Prominent Highlighted Showcase Grid */}
      <div className="milestones-bento-grid">
        {filteredMilestones.map((item) => {
          const isFeatured = item.id === 'ieee-ctu-2025';
          return (
            <article
              key={item.id}
              className={`milestone-award-card ${isFeatured ? 'milestone-lead-card' : ''} tier-${item.rankTier || 'gold'}`}
            >
              {/* Photo Showcase when available */}
              {item.image && (
                <div
                  className={`milestone-media-box ${isFeatured ? 'lead-media' : 'card-media'}`}
                  onClick={() => openPhoto(item)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      openPhoto(item);
                    }
                  }}
                  title={`Inspect ${item.project} visual`}
                >
                  <img
                    src={item.image}
                    alt={item.imageAlt || item.title}
                    className="milestone-media-img"
                    loading="lazy"
                  />
                  <div className="highlight-photo-vignette" />
                  <div className="highlight-photo-sheen" />

                  <div className="highlight-photo-chrome">
                    <span className="highlight-project-tag mono">
                      <Radio size={11} />
                      <span>{item.project}</span>
                    </span>
                    <span className="highlight-expand-pill mono">
                      <Maximize2 size={11} />
                    </span>
                  </div>
                </div>
              )}

              {/* Card Body */}
              <div className="milestone-card-content">
                <div className="milestone-top-meta">
                  <span className={`milestone-rank-pill mono tier-${item.rankTier || 'gold'}`}>
                    <Trophy size={11} />
                    <span>{item.badge}</span>
                  </span>
                  <span className="milestone-date-pill mono">
                    <Calendar size={11} />
                    <span>{item.dateLabel}</span>
                  </span>
                </div>

                <h3 className="milestone-card-title">{item.title}</h3>

                <div className="milestone-org-line mono">
                  <span className="milestone-project-name">{item.project}</span>
                  <span className="milestone-sep">•</span>
                  <span className="milestone-venue">
                    <MapPin size={11} />
                    <span>{item.organization}</span>
                  </span>
                </div>

                <p className="milestone-card-desc">{item.description}</p>

                {/* Verified Proof Links */}
                {item.links && item.links.length > 0 && (
                  <div className="milestone-links-row">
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
              </div>
            </article>
          );
        })}
      </div>

      {/* Milestone Photography Lightbox */}
      {activePhoto && (
        <div
          className="lightbox-overlay"
          onClick={() => {
            sound.playClick();
            setActivePhoto(null);
          }}
        >
          <div className="lightbox-modal milestone-lightbox" onClick={(e) => e.stopPropagation()}>
            <div className="lightbox-header">
              <div className="lh-left">
                <span className="milestone-rank-pill mono tier-gold">{activePhoto.badge}</span>
                <h4 className="lh-title">{activePhoto.title}</h4>
                <span className="lh-eco mono">{activePhoto.project}</span>
              </div>

              <div className="lh-right">
                <button
                  type="button"
                  className="lh-close-btn"
                  onClick={() => {
                    sound.playClick();
                    setActivePhoto(null);
                  }}
                  aria-label="Close modal"
                >
                  <X size={18} />
                </button>
              </div>
            </div>

            <div className="lightbox-image-container studio-display-lightbox">
              <img
                src={activePhoto.image}
                alt=""
                aria-hidden="true"
                className="lightbox-ambient-backdrop"
              />
              <img
                src={activePhoto.image}
                alt={activePhoto.imageAlt || activePhoto.title}
                className="lightbox-full-img"
              />
            </div>

            <div className="lightbox-footer">
              <div className="lf-copy">
                <p className="lf-quote">{activePhoto.description}</p>
              </div>
              <div className="lf-tags mono">
                <span className="lf-tag">{activePhoto.organization}</span>
                <span className="lf-tag">{activePhoto.dateLabel}</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
