import React, { useState, useEffect } from 'react';
import { personalInfo } from '../data/portfolioData';
import { Award, Maximize2, X, Radio } from 'lucide-react';
import { sound } from '../utils/sound';

export default function Bio() {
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

  const featuredMilestone = personalInfo.highlights.find((item) => item.featured) || personalInfo.highlights[0];
  const secondaryMilestones = personalInfo.highlights.filter((item) => item !== featuredMilestone);

  const openMilestonePhoto = (item) => {
    if (!item?.image) return;
    sound.playClick();
    setActivePhoto(item);
  };

  return (
    <section className="section-block" id="about">
      <div className="section-header">
        <span className="section-badge mono">BACKGROUND</span>
        <h2 className="section-title">About &amp; Philosophy</h2>
        <p className="section-desc">
          A disciplined, human-centric approach to software engineering and systems design.
        </p>
      </div>

      <div className="about-grid">
        {/* Left Column: Personal Narrative */}
        <div className="about-narrative">
          {personalInfo.about.map((p, idx) => (
            <p key={idx} className="about-paragraph">{p}</p>
          ))}

          <div className="about-quick-specs">
            <div className="spec-item">
              <span className="spec-label mono">LOCATION</span>
              <span className="spec-value">{personalInfo.location}</span>
            </div>
            <div className="spec-item">
              <span className="spec-label mono">TIMEZONE</span>
              <span className="spec-value">{personalInfo.timezone}</span>
            </div>
            <div className="spec-item">
              <span className="spec-label mono">STATUS</span>
              <span className="spec-value">{personalInfo.status}</span>
            </div>
          </div>
        </div>

        {/* Right Column: Distinctions & Highlights */}
        <div className="about-highlights">
          <div className="highlights-header">
            <Award size={16} />
            <span className="highlights-title mono">MILESTONES &amp; DISTINCTIONS</span>
          </div>

          <div className="highlights-stack">
            {/* Featured Distinction Card: IEEE Connecting the Unconnected 1st Winner — Project Ntulelenet */}
            {featuredMilestone && (
              <article className="highlight-card highlight-featured">
                {featuredMilestone.image && (
                  <div
                    className="highlight-photo-frame featured-frame"
                    onClick={() => openMilestonePhoto(featuredMilestone)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        openMilestonePhoto(featuredMilestone);
                      }
                    }}
                    title="Inspect field deployment visual"
                  >
                    <img
                      src={featuredMilestone.image}
                      alt={featuredMilestone.imageAlt || featuredMilestone.title}
                      className="highlight-photo-img"
                      loading="lazy"
                    />
                    <div className="highlight-photo-vignette" />
                    <div className="highlight-photo-sheen" />

                    <div className="highlight-photo-chrome">
                      <span className="highlight-project-tag mono">
                        <Radio size={11} />
                        <span>{featuredMilestone.project}</span>
                      </span>
                      <span className="highlight-expand-pill mono">
                        <Maximize2 size={11} />
                      </span>
                    </div>
                  </div>
                )}

                <div className="highlight-body">
                  <div className="highlight-badges-row">
                    <span className="highlight-winner-pill mono">{featuredMilestone.badge}</span>
                    <span className="highlight-year mono">{featuredMilestone.year}</span>
                  </div>

                  <div className="highlight-head">
                    <h4 className="highlight-title">{featuredMilestone.title}</h4>
                  </div>

                  <p className="highlight-desc">{featuredMilestone.description}</p>
                </div>
              </article>
            )}

            {/* Secondary Distinction Cards */}
            {secondaryMilestones.map((item, idx) => (
              <article key={idx} className="highlight-card highlight-split">
                {item.image && (
                  <div
                    className="highlight-photo-frame thumb-frame"
                    onClick={() => openMilestonePhoto(item)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        openMilestonePhoto(item);
                      }
                    }}
                    title={`Inspect ${item.title}`}
                  >
                    <img
                      src={item.image}
                      alt={item.imageAlt || item.title}
                      className="highlight-photo-img"
                      loading="lazy"
                    />
                    <div className="highlight-photo-vignette" />
                    <div className="highlight-photo-sheen" />
                    <span className="thumb-expand-icon">
                      <Maximize2 size={10} />
                    </span>
                  </div>
                )}

                <div className="highlight-body">
                  <div className="highlight-head">
                    <h4 className="highlight-title">{item.title}</h4>
                    <span className="highlight-year mono">{item.year}</span>
                  </div>
                  <p className="highlight-desc">{item.description}</p>
                </div>
              </article>
            ))}
          </div>
        </div>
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
                {activePhoto.badge && (
                  <span className="highlight-winner-pill mono">{activePhoto.badge}</span>
                )}
                <h4 className="lh-title">{activePhoto.title}</h4>
                {activePhoto.project && (
                  <span className="lh-eco mono">{activePhoto.project}</span>
                )}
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
                className="lightbox-full-img realistic-frame-img"
              />
            </div>

            <div className="lightbox-footer">
              <div className="lf-copy">
                <p className="lf-quote">{activePhoto.description}</p>
              </div>
              <div className="lf-tags mono">
                <span className="lf-tag">{activePhoto.caption}</span>
                <span className="lf-tag">{activePhoto.year}</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
