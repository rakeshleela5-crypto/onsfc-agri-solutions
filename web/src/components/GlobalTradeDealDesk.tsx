import React from 'react';
import { Globe, ArrowUpRight, ShieldCheck, Ship, Factory, CheckCircle2 } from 'lucide-react';
import { GLOBAL_TRADE_SECTORS, GlobalTradeSector, TOTAL_MULTISECTOR_MAKERS, TOTAL_MULTISECTOR_PARTNERS } from '../data/globalTradeSectors';

interface GlobalTradeDealDeskProps {
  onSelectTradeSector: (sector: GlobalTradeSector) => void;
}

export const GlobalTradeDealDesk: React.FC<GlobalTradeDealDeskProps> = ({ onSelectTradeSector }) => {
  return (
    <section
      id="global-trade-deals"
      className="py-20 bg-gradient-to-b from-slate-50 via-white to-emerald-50/40 border-b border-slate-200"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="text-center max-w-4xl mx-auto mb-12 space-y-4">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-amber-100 border border-amber-300 text-amber-950 text-xs font-bold uppercase tracking-wider">
            <Globe className="w-4 h-4 text-emerald-700" />
            <span>ONSFC Global EXIM &amp; Merchant Export Division</span>
          </div>

          <h2 className="text-3xl sm:text-4xl font-extrabold font-serif text-slate-900 tracking-tight">
            India × Canada (0% Duty) &amp; India × USA ($500B) Multi-Sector Trade Desk
          </h2>

          <p className="text-slate-600 text-base sm:text-lg leading-relaxed">
            Beyond our core Gooty NH-44 dry agricultural commodities hub, ONSFC aggregates &amp; merchant-exports{' '}
            <strong>all 9 bilateral Trade Deal product verticals ({TOTAL_MULTISECTOR_MAKERS.toLocaleString()}+ South India original manufacturers → {TOTAL_MULTISECTOR_PARTNERS.toLocaleString()}+ export buyers &amp; EXIM houses)</strong> across Karnataka, Andhra Pradesh,
            Telangana, and Tamil Nadu—linking verified South Indian factories with US, Canadian &amp; EXIM buyers.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-3 pt-2 text-xs font-semibold">
            <span className="inline-flex items-center gap-1.5 bg-emerald-900 text-emerald-100 px-3 py-1.5 rounded-lg">
              <CheckCircle2 className="w-4 h-4 text-amber-300" />
              Canada CEPA: 0% Duty on 99.6% Exports (CAD 70B by 2030)
            </span>
            <span className="inline-flex items-center gap-1.5 bg-slate-900 text-amber-300 px-3 py-1.5 rounded-lg">
              <Ship className="w-4 h-4 text-emerald-400" />
              US–India Deal: $500B Goal + &ldquo;Test Once&rdquo; Standards
            </span>
            <span className="inline-flex items-center gap-1.5 bg-amber-50 border border-amber-300 text-amber-950 px-3 py-1.5 rounded-lg">
              <ShieldCheck className="w-4 h-4 text-emerald-700" />
              Farm Safeguards Intact (Dairy, Ragi, Maize, Cereals, Spices)
            </span>
          </div>
        </div>

        {/* 9 Multi-Sector Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {GLOBAL_TRADE_SECTORS.map((sector) => (
            <div
              key={sector.id}
              className="bg-white rounded-2xl border border-slate-200 hover:border-emerald-500/60 shadow-sm hover:shadow-md transition-all p-6 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-3">
                  <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-1 rounded-full">
                    <Factory className="w-3.5 h-3.5 text-emerald-600" />
                    <span>{sector.badge}</span>
                  </span>
                  <span className="text-[11px] font-extrabold text-amber-800 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-md">
                    {sector.makerCount.toLocaleString()} Makers → {sector.partnerCount.toLocaleString()} Buyers
                  </span>
                </div>

                <h3 className="text-lg font-bold font-serif text-slate-900 mb-3">
                  {sector.title}
                </h3>

                <div className="grid grid-cols-2 gap-2 mb-4 text-xs">
                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-2.5">
                    <span className="text-[10px] font-bold uppercase text-slate-500 block">Canada CEPA</span>
                    <span className="font-bold text-emerald-700">{sector.canadaDeal}</span>
                  </div>
                  <div className="bg-amber-50/70 border border-amber-200 rounded-xl p-2.5">
                    <span className="text-[10px] font-bold uppercase text-amber-800 block">USA Trade Deal</span>
                    <span className="font-bold text-slate-900">{sector.usDeal}</span>
                  </div>
                </div>

                <p className="text-xs text-slate-600 leading-relaxed mb-3">
                  {sector.onsfcModel}
                </p>

                <div className="text-[11px] text-slate-500 border-t border-slate-100 pt-2.5">
                  <span className="font-semibold text-slate-700">Key Clusters: </span>
                  {sector.southIndiaHubs}
                </div>
              </div>

              <button
                type="button"
                onClick={() => onSelectTradeSector(sector)}
                className="mt-5 w-full bg-slate-900 hover:bg-emerald-800 text-white font-bold text-xs py-2.5 px-4 rounded-xl transition-colors flex items-center justify-center gap-1.5"
              >
                <span>Source / Export Inquiry</span>
                <ArrowUpRight className="w-4 h-4 text-amber-300" />
              </button>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};
