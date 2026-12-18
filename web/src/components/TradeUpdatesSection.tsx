import React, { useEffect, useState } from 'react';
import { ExternalLink, PlayCircle, Sparkles, Video } from 'lucide-react';

interface UpdateItem {
  track_id: string;
  division: string;
  headline: string;
  summary: string;
  meta_headline?: string;
  google_headlines?: string[];
  drive_short_45s_url?: string;
  drive_long_68s_url?: string;
  drive_poster_url?: string;
}

interface UpdatesFeed {
  date_ist: string;
  drive_folder_url?: string;
  portal_url?: string;
  whatsapp?: string;
  updates: UpdateItem[];
}

const FALLBACK_FEED: UpdatesFeed = {
  date_ist: '2026-12-18',
  whatsapp: '+91 9390553301',
  updates: [
    {
      track_id: 'div1_staples',
      division: 'Division 1 - Core 4-State Agri & Institutional Food (231,285 buyers)',
      headline: 'Farm-Direct 12-Month Aged Sona Masoori Rice, Unpolished Toor Dal & Bold Groundnut Kernels from Gooty',
      summary: 'Contracted across 5,000 Gooty & Bagepalli dryland farmers; <8.5% moisture pneumatic Sortex grading; 25kg hostel/kirana trial bags and 10-25 MT lorries with GST billing.',
      meta_headline: 'Farm-Direct Sona Masoori & Dal',
    },
    {
      track_id: 'div2_exim',
      division: 'Division 2 - US, Canada, EU & GCC Bilateral Trade Deals (10,365 buyers | 9,169 makers)',
      headline: 'Direct South India Factory & Agri-Spice Exports Under India-US, Canada CEPA & EU/GCC Trade Access',
      summary: 'Consolidating Apparel (CA 18%->0%), Leather, Seafood, Auto Components, Granite & Spices from 9,169 audited South India makers to Chennai, Krishnapatnam & Mangaluru ports.',
      meta_headline: 'South India 0%-Tariff EXIM Desk',
    },
    {
      track_id: 'div3_byproducts',
      division: 'Division 3 - Industrial Biomass & Mill Byproducts (9,187 industrial buyers)',
      headline: 'Daily Bulk Dry Rice Husk, 90mm Briquettes, Baled Groundnut Haulms, RHA Silica & Oilseed DOC',
      summary: 'Steady factory-gate FOR lorry loads from contracted AP, Karnataka & Telangana mills serving brick kilns, AAC block plants, paper mills, cattle feed mills & dairy farms.',
      meta_headline: 'Daily Dry Rice Husk & Briquettes',
    },
  ],
};

interface TradeUpdatesSectionProps {
  onOpenRfq: () => void;
}

export const TradeUpdatesSection: React.FC<TradeUpdatesSectionProps> = ({ onOpenRfq }) => {
  const [feed, setFeed] = useState<UpdatesFeed>(FALLBACK_FEED);

  useEffect(() => {
    let active = true;
    fetch('/social-updates.json')
      .then((res) => (res.ok ? res.json() : null))
      .then((data: UpdatesFeed | null) => {
        if (active && data && Array.isArray(data.updates) && data.updates.length > 0) {
          setFeed(data);
        }
      })
      .catch(() => {
        // Retain verified static fallback if offline or pre-deploy
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <section id="updates" className="py-16 bg-slate-900 text-white border-t border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-10">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-950 border border-emerald-700/60 text-emerald-300 text-xs font-bold uppercase tracking-wider mb-3">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Daily Trade &amp; Video Dispatch • {feed.date_ist}</span>
            </div>
            <h2 className="text-2xl sm:text-4xl font-extrabold font-serif tracking-tight">
              Live Procurement &amp; Export Campaign Highlights
            </h2>
            <p className="text-slate-300 mt-2 max-w-2xl text-sm sm:text-base">
              Verified daily supply briefings and product reels across Domestic Staples, Global Trade Deals, and Industrial Biomass.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            {feed.drive_folder_url && (
              <a
                href={feed.drive_folder_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 bg-slate-800 hover:bg-slate-700 border border-slate-600 text-slate-100 px-4 py-2.5 rounded-lg text-sm font-semibold transition-colors"
              >
                <Video className="w-4 h-4 text-amber-300" />
                <span>Promo Reels Folder</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            )}
            <a
              href="/rss.xml"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 bg-slate-800/70 hover:bg-slate-700 border border-slate-700 text-slate-300 px-3.5 py-2.5 rounded-lg text-xs font-semibold transition-colors"
            >
              <span>RSS Feed</span>
            </a>
            <button
              type="button"
              onClick={onOpenRfq}
              className="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold px-4 py-2.5 rounded-lg text-sm transition-colors"
            >
              Request Today Rate Card
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {feed.updates.map((item) => (
            <article
              key={item.track_id}
              className="bg-slate-800/60 border border-slate-700 rounded-2xl p-6 flex flex-col justify-between gap-5"
            >
              <div>
                <div className="text-xs font-bold uppercase tracking-wider text-emerald-400 mb-2">
                  {item.division}
                </div>
                <h3 className="text-lg font-bold text-white leading-snug mb-3">
                  {item.headline}
                </h3>
                <p className="text-sm text-slate-300 leading-relaxed">
                  {item.summary}
                </p>
              </div>

              <div className="pt-4 border-t border-slate-700/70 flex flex-wrap items-center gap-2">
                {item.drive_short_45s_url && (
                  <a
                    href={item.drive_short_45s_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 bg-emerald-950 hover:bg-emerald-900 border border-emerald-700/70 text-emerald-300 px-3 py-1.5 rounded-lg text-xs font-semibold"
                  >
                    <PlayCircle className="w-3.5 h-3.5" />
                    <span>45s Reel</span>
                  </a>
                )}
                {item.drive_long_68s_url && (
                  <a
                    href={item.drive_long_68s_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 bg-sky-950 hover:bg-sky-900 border border-sky-700/70 text-sky-300 px-3 py-1.5 rounded-lg text-xs font-semibold"
                  >
                    <PlayCircle className="w-3.5 h-3.5" />
                    <span>68s Explainer</span>
                  </a>
                )}
                <button
                  type="button"
                  onClick={onOpenRfq}
                  className="ml-auto text-xs font-bold text-amber-300 hover:text-amber-200 underline underline-offset-4"
                >
                  Book Quote / Sample →
                </button>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
};
