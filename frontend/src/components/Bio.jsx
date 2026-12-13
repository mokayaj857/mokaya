import React from 'react';
import { personalInfo } from '../data/portfolioData';
import { Trophy, ArrowUpRight } from 'lucide-react';

export default function Bio() {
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
        </div>

        {/* Right Column: Engineering Specs & Distinction Summary */}
        <div className="about-highlights">
          <div className="about-quick-specs" style={{ marginTop: 0 }}>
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
            <div className="spec-item">
              <span className="spec-label mono">COMPETITIVE RECORD</span>
              <span className="spec-value">{personalInfo.highlights.length} Verified Awards</span>
            </div>
          </div>

          <a href="#milestones" className="bio-awards-cta">
            <div className="bio-awards-cta-left">
              <Trophy size={16} className="bio-trophy-icon" />
              <div>
                <div className="bio-awards-cta-title">Explore All Milestones &amp; Distinctions</div>
                <div className="bio-awards-cta-sub mono">
                  IEEE CTU 1st Winner · Kenya Tech AI 2026 · Innovation Week · Avalanche
                </div>
              </div>
            </div>
            <ArrowUpRight size={16} />
          </a>
        </div>
      </div>
    </section>
  );
}
